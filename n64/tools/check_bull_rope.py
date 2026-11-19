#!/usr/bin/env python3
"""Verify earned attachment, attached restore, release and bull-door exit."""
import argparse
import csv
import json
import math
from pathlib import Path
import re

from check_appearance import check as appearances
from mr64events import fnv


def attachment(path):
    result = {}
    for line in path.read_text().splitlines():
        if not line.startswith('MR64H '):
            continue
        _, tick, rope, vx, vy, vz, cooldown = line.split()
        tick = int(tick)
        if tick in result:
            raise ValueError('duplicate attachment row')
        result[tick] = (int(rope), float(vx), float(vy), float(vz), float(cooldown))
    return result


def check(host, rom, entities, campaign, destination='SLIDE', component='rope', state='3'):
    base = appearances(host, rom, entities, campaign, destination=destination, component=component, state=state)
    ticks = set(range(1, base['player_rows'] + 1))
    expected, actual = attachment(host), attachment(rom)
    complete = set(expected) == ticks and set(actual) == ticks
    bad = []
    for t in expected.keys() | actual.keys():
        a, b = expected.get(t), actual.get(t)
        if a is None or b is None or a[0] != b[0] or b[0] not in (-1, 0) or any(
                not math.isfinite(x) or not math.isfinite(y) or abs(x - y) > 2e-6
                for x, y in zip(a[1:], b[1:])) or not 0 <= b[-1] <= .500001:
            bad.append(t)
    changes = [(t, a[0]) for t, a in sorted(actual.items())
               if t == 1 or t - 1 not in actual or actual[t - 1][0] != a[0]]
    lifecycle = len(changes) == 3 and [v for _, v in changes] == [-1, 0, -1]
    caught, released = (changes[1][0], changes[2][0]) if lifecycle else (None, None)
    target = {}
    for line in rom.read_text().splitlines():
        if line.startswith('MR64Z '):
            _, t, n, enabled, x, y, z = line.split()
            target[int(t), int(n, 16)] = int(enabled), float(x), float(y), float(z)
    mask = [(t, target[t, fnv('BULLMASK')][0]) for t in sorted(ticks)
            if (t, fnv('BULLMASK')) in target]
    mask_changes = [(t, value) for i, (t, value) in enumerate(mask) if not i or mask[i - 1][1] != value]
    door = [(t, a[2]) for (t, n), a in sorted(target.items()) if n == fnv('BULLDOOR')]
    ring = [(t, a[2]) for (t, n), a in sorted(target.items()) if n == fnv('BULLRING')]
    attached_door = [y for t, y in door if lifecycle and caught <= t < released]
    attached_ring = [y for t, y in ring if lifecycle and caught <= t < released]
    actions = (lifecycle and mask_changes == [(1, 1), (caught, 0)] and attached_door and
               max(attached_door) > 4.013 and attached_ring and max(attached_ring) - min(attached_ring) > 2.5)
    restored = []
    for line in rom.read_text().splitlines():
        m = re.fullmatch(r'MR64 rope snapshot tick=(\d+) bytes=(\d+) rope=(-?\d+)', line)
        if m:
            restored.append(tuple(map(int, m.groups())))
    actual_restore = (len(restored) == 1 and restored[0][1] > 0 and restored[0][2] == 0 and
                      lifecycle and caught < restored[0][0] < released and
                      actual[restored[0][0]][0] == 0)
    host_restores = [int(m[1]) for m in re.finditer(r'MR64 snapshot restored tick=(\d+) ', host.read_text())]
    host_attached_restore = lifecycle and any(caught < t < released for t in host_restores)
    release_cooldown = lifecycle and actual[released][-1] > .45
    passed = bool(base['passed'] and complete and not bad and lifecycle and actions and
                  actual_restore and host_attached_restore and release_cooldown)
    return dict(passed=passed, appearance=base, attachment_rows=len(actual), attachment_complete=complete,
                attachment_changes=changes, first_attachment_mismatches=bad[:5],
                caught_tick=caught, released_tick=released, mask_changes=mask_changes,
                attached_door_max_y=max(attached_door) if attached_door else None,
                attached_ring_min_y=min(attached_ring) if attached_ring else None,
                actions=bool(actions), snapshot=restored, actual_attached_restore=bool(actual_restore),
                host_attached_restore=bool(host_attached_restore), host_restores=host_restores,
                release_cooldown=bool(release_cooldown))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('host', 'rom', 'entities', 'campaign'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    result = check(args.host, args.rom, args.entities, args.campaign)
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result['passed'] else 1)
