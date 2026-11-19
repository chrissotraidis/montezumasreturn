#!/usr/bin/env python3
"""Normal platform boarding/ride/exit and moving snapshot evidence."""
import argparse
import csv
import json
import math
from pathlib import Path
import re
from check_bull_rope import check as rope


def paths(path):
    result = {}
    for line in path.read_text().splitlines():
        if not line.startswith('MR64CV '):
            continue
        _, tick, instance, enabled, *values = line.split()
        key = int(tick), int(instance)
        if key in result or len(values) != 13:
            raise ValueError('duplicate/malformed conveyor row')
        floats = tuple(map(float, values))
        if not all(math.isfinite(x) for x in floats):
            raise ValueError('nonfinite conveyor row')
        result[key] = (int(enabled), *floats)
    return result


def check(host, rom, entities, campaign, destination='SWITCHD', component='conveyor', state='3'):
    base = rope(host, rom, entities, campaign, destination=destination, component=component, state=state)
    rows = list(csv.DictReader(campaign.open()))
    by_tick = {int(r['tick']): r for r in rows}
    ticks = {t for t, r in by_tick.items() if r['room'] == 'CONVOY'}
    a, b = paths(host), paths(rom)
    instances = {i for t, i in b}
    complete = len(instances) == 12 and set(a) == set(b) == {(t, i) for t in ticks for i in instances}
    bad = [key for key in a.keys() | b.keys() if key not in a or key not in b or
           a[key][0] != b[key][0] or any(abs(x-y) > 2e-6 for x, y in zip(a[key][1:], b[key][1:]))]
    snapshots = [tuple(map(int, m)) for m in re.findall(r'^MR64 conveyor snapshot tick=(\d+) bytes=(\d+)$', rom.read_text(), re.M)]
    restored = len(snapshots) == 1 and snapshots[0][0] in ticks and snapshots[0][1] > 0
    if restored:
        row = by_tick[snapshots[0][0]]
        restored &= 125 < float(row['player_x']) < 128 and float(row['player_y']) > 35
    messages = ['jumping toward the descending conveyor plate', 'landed on the original conveyor plate',
                'rode the plate above the last CONVOY rail', 'dropped into original SwitchD']
    text = host.read_text()
    offsets = [text.find(message) for message in messages]
    route = all(p >= 0 for p in offsets) and offsets == sorted(offsets)
    ride = [r for r in rows if r['room'] == 'CONVOY' and float(r['player_x']) > 132.4 and float(r['player_y']) > 36]
    host_restores = [int(t) for t in re.findall(r'MR64 snapshot restored tick=(\d+) ', text)]
    moving_host_restore = any(t in ticks and 120 < float(by_tick[t]['player_x']) < 132 for t in host_restores)
    motion = complete and all(max(v[1] for (t, i), v in b.items() if i == instance) -
                              min(v[1] for (t, i), v in b.items() if i == instance) > 10 for instance in instances)
    passed = bool(base['passed'] and complete and not bad and restored and route and ride and moving_host_restore and motion)
    return dict(passed=passed, rope=base, conveyor_ticks=len(ticks), path_rows=len(b), instances=sorted(instances),
                complete=complete, first_path_mismatches=bad[:5], snapshots=snapshots, moving_rom_restore=bool(restored),
                host_restores=host_restores, moving_host_restore=moving_host_restore, route=route,
                rode_above_rail=bool(ride), all_platforms_moved=bool(motion))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('host', 'rom', 'entities', 'campaign'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    result = check(args.host, args.rom, args.entities, args.campaign)
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result['passed'] else 1)
