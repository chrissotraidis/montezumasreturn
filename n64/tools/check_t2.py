#!/usr/bin/env python3
"""Full ordinary T2 progression and portable boss/factory/save evidence."""
import argparse
import csv
import json
import math
from pathlib import Path
import re
from check_conveyor import check as conveyor
from check_factory_lifecycle import check as lifecycle

SKULLS = ('SKB0', 'SKB1', 'SKB2')


def check(host, rom, entities, campaign, rom_entities):
    base = conveyor(host, rom, entities, campaign, destination='T2DOWN', component='t2', state='4')
    cycles = lifecycle(host, rom)
    with campaign.open() as stream:
        rows = {int(r['tick']): r for r in csv.DictReader(stream)}
    expected, changes, health, door = {}, {}, {}, []
    with entities.open() as stream:
        for r in csv.DictReader(stream):
            t, name = int(r['tick']), r['id']
            if name == 'SKDEND':
                door.append((t, float(r['y'])))
            if name not in SKULLS:
                continue
            value = float(r['health'])
            if not math.isfinite(value):
                raise ValueError('nonfinite host skull health')
            health[t, name] = value
            if changes.get(name) != value:
                expected[t, name] = value
                changes[name] = value
    actual = {}
    with rom_entities.open() as stream:
        for r in csv.DictReader(stream):
            if r['id'] not in SKULLS:
                continue
            key = int(r['tick']), r['id']
            if key in actual or not math.isfinite(float(r['health'])):
                raise ValueError('duplicate/nonfinite skull health')
            actual[key] = float(r['health'])
    # The ROM emits both an initial state and an unchanged tick-2 observation.
    # Require every host change and verify every actual observation against
    # the host's full per-tick state, including those repeated observations.
    health_bad = [k for k, value in actual.items() if k not in health or abs(value-health[k]) > .000051]
    missing_changes = sorted(expected.keys()-actual.keys())
    parity = not health_bad and not missing_changes
    deaths = {name: min((t for (t, n), h in actual.items() if n == name and h <= 0), default=None) for name in SKULLS}
    all_dead = all(t is not None for t in deaths.values())
    snapshots = [tuple(map(int, m)) for m in re.findall(
        r'^MR64 skull snapshot tick=(\d+) bytes=(\d+) alive=(\d+) dead=(\d+)$', rom.read_text(), re.M)]
    restored = len(snapshots) == 1
    if restored:
        tick, size, alive, dead = snapshots[0]
        observed_dead = sum(health.get((tick, name), 1) <= 0 for name in SKULLS)
        restored = (size > 0 and tick in rows and rows[tick]['room'] == 'SKBROOM' and
                    0 < alive < 3 and 0 < dead < 3 and alive+dead == 3 and observed_dead == dead)
    host_ticks = [int(t) for t in re.findall(r'MR64 snapshot restored tick=(\d+) ', host.read_text())]
    host_boss_restore = any(t in rows and rows[t]['room'] == 'SKBROOM' and
                            0 < sum(health.get((t, n), 1) <= 0 for n in SKULLS) < 3 for t in host_ticks)
    counts = []
    for path in (host, rom):
        values = re.findall(r'^MR64 factories produced=(\d+) rejected=(\d+)$', path.read_text(), re.M)
        counts.append(tuple(map(int, values[0])) if len(values) == 1 else None)
    factories = counts[0] is not None and counts[0] == counts[1] and counts[0][0] > 0 and counts[0][1] == 0
    maximum = max(rows, default=0)
    final = rows.get(maximum, {})
    finish = (final.get('room') == 'T2DOWN' and final.get('state') == '4' and
              float(final.get('player_y', 0)) < -34 and int(final.get('lives', 0)) > 0 and
              float(final.get('health', 0)) > 0 and 'completed the authored normal T2 exit' in host.read_text())
    opened = bool(door) and max(y for t, y in door)-min(y for t, y in door) > 1.65
    passed = bool(base['passed'] and cycles['passed'] and parity and all_dead and restored and
                  host_boss_restore and factories and finish and opened)
    return dict(passed=passed, conveyor=base, lifecycle=cycles, skull_health_parity=parity,
                skull_health_observations=len(actual), required_health_changes=len(expected),
                first_health_mismatches=health_bad[:5], missing_health_changes=missing_changes[:5],
                skull_health_tolerance=.000051, skull_deaths=deaths, skull_snapshot=snapshots,
                actual_boss_restore=bool(restored), host_boss_restore=host_boss_restore,
                factory_counts=counts, factory_parity=factories, host_exit_door_opened=opened,
                final=final, authored_exit=finish)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('host', 'rom', 'entities', 'campaign', 'rom_entities'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    result = check(args.host, args.rom, args.entities, args.campaign, args.rom_entities)
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result['passed'] else 1)
