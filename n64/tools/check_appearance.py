#!/usr/bin/env python3
"""Check earned body activation, complete target parity and ROM restores."""
import argparse
import csv
import json
import math
from pathlib import Path
import re

from check_inventory import stock
from check_swimming import orientation, vitals
from mr64events import fnv


def check(host, rom, entities, campaign, destination='ENDOR', component='appearance', state='3'):
    text = rom.read_text()
    expected, actual = stock(host), stock(rom)
    rows = list(csv.DictReader(campaign.open()))
    ticks = {int(r['tick']) for r in rows}
    transitions = {}
    for name in ('SKEY', 'HDKEY1', 'RING', 'WATKEY'):
        series = sorted((t, c) for (t, n), c in actual.items() if n == fnv(name))
        transitions[name] = [(t, c) for i, (t, c) in enumerate(series)
                             if not i or series[i - 1][1] != c]
    earned = all([c for _, c in transitions[n]] == counts for n, counts in
                 (('SKEY', [0, 1, 0]), ('HDKEY1', [0, 1, 2, 1, 0]),
                  ('RING', [0, 1, 0]), ('WATKEY', [0, 1, 0])))
    wanted = {fnv(n): n for n in ('SKINKEY', 'BULLRING', 'APPROACH', 'WATWHEEL', 'BULLMASK', 'BULLDOOR')}
    target = {}
    for line in text.splitlines():
        if not line.startswith('MR64Z '):
            continue
        _, tick, ident, enabled, x, y, z = line.split()
        key = int(tick), int(ident, 16)
        if key in target:
            raise ValueError('duplicate target row')
        target[key] = int(enabled), float(x), float(y), float(z)
    reference = {(int(r['tick']), fnv(r['id'])):
                 (int(r['active']), *[float(r[k]) for k in ('x', 'y', 'z')])
                 for r in csv.DictReader(entities.open()) if r['id'] in wanted.values()}
    complete = (ticks == set(range(1, len(rows) + 1)) and
                set(target) == {(t, n) for t in ticks for n in wanted} and
                set(reference) == set(target))
    pose_bad = []
    for key in reference.keys() | target.keys():
        a, b = reference.get(key), target.get(key)
        if a is None or b is None or a[0] != b[0] or any(
                not math.isfinite(x) or not math.isfinite(y) or abs(x - y) > .000051
                for x, y in zip(a[1:], b[1:])):
            pose_bad.append(key)
    activations = {}
    for name, item in (('SKINKEY', 'SKEY'), ('BULLRING', 'RING')):
        series = sorted((t, p[0]) for (t, n), p in target.items() if n == fnv(name))
        changes = [(t, v) for i, (t, v) in enumerate(series) if not i or series[i - 1][1] != v]
        activations[name] = changes
        earned &= (len(changes) == 2 and [v for _, v in changes] == [0, 1] and
                   changes[-1][0] == transitions[item][-1][0])
    snapshots = []
    for line in text.splitlines():
        m = re.fullmatch(r'MR64 appearance snapshot tick=(\d+) bytes=(\d+) target=([0-9a-f]+)', line)
        if m:
            snapshots.append((int(m[1]), int(m[2]), int(m[3], 16)))
    restored = len(snapshots) == 2 and {n for _, _, n in snapshots} == {fnv('SKINKEY'), fnv('BULLRING')}
    restored &= all(b > 0 and t in ticks and target.get((t, n), (0,))[0] == 1 and
                    t == activations[wanted[n]][-1][0] for t, b, n in snapshots)
    telemetry = True
    for parser in (orientation, vitals):
        a, b = parser(host), parser(rom)
        telemetry &= set(a) == ticks and set(b) == ticks and all(
            all(math.isfinite(x) and math.isfinite(y) and abs(x - y) <= 2e-6
                for x, y in zip(a[t], b[t])) for t in a.keys() & b.keys())
    inventory = expected == actual and len(actual) == 7 * len(rows) and {t for t, _ in actual} == ticks
    final = rows[-1] if rows else {}
    finished = ('fixture finished after ' in host.read_text() and f'MR64 DONE ok {component} component' in text and
                final.get('room') == destination and final.get('checkpoint') == '1' and final.get('state') == state)
    passed = complete and not pose_bad and earned and restored and telemetry and inventory and finished
    return dict(passed=passed, player_rows=len(rows), target_rows=len(target), inventory_rows=len(actual),
                complete=complete, inventory_parity=inventory, angular_vitals_parity=telemetry,
                earned=earned, key_transitions=transitions, activations=activations,
                snapshots=snapshots, restored=restored, first_pose_mismatches=pose_bad[:5], final=final)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('host', 'rom', 'entities', 'campaign'):
        p.add_argument(name, type=Path)
    a = p.parse_args()
    result = check(a.host, a.rom, a.entities, a.campaign)
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result['passed'] else 1)
