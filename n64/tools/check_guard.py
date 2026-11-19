#!/usr/bin/env python3
"""Independent guard telemetry, earned-key route and snapshot outcome checks."""
import argparse
import csv
import json
import math
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'scripts'))
from fixtures.spikes_well import is_hidden_key
from check_inventory import stock
from mr64events import fnv


def check(entities, log, campaign, host):
    expected = {}
    key_states = {}
    with entities.open() as source:
        for row in csv.DictReader(source):
            if row['id'] == 'SKG_GUARD':
                expected[int(row['tick'])] = tuple(float(row[k]) for k in ('x', 'y', 'z', 'health'))
            if is_hidden_key(row, 'HDKEE'):
                key_states.setdefault(row['object'], set()).add(int(row['active']))
    text = log.read_text()
    actual = {}
    alive = {}
    for line in text.splitlines():
        if line.startswith('MR64GUARD '):
            words = line.split()
            tick = int(words[1])
            if tick in actual:
                raise ValueError('duplicate guard row')
            actual[tick] = tuple(map(float, words[2:6]))
            alive[tick] = int(words[7])
    mismatches = []
    for tick in expected.keys() | actual.keys():
        a, b = expected.get(tick), actual.get(tick)
        if a is None or b is None or any(not math.isfinite(y) or abs(x - y) > .000051 for x, y in zip(a, b)):
            mismatches.append(tick)
    restores = [tuple(map(int, values)) for values in re.findall(r'MR64 guard snapshot tick=(\d+) bytes=(\d+)', text)]
    rows = list(csv.DictReader(campaign.open()))
    last = rows[-1]
    final_tick = max(actual, default=0)
    minimum = min((v[1] for v in actual.values()), default=-math.inf)
    # A radius-wide band distinguishes staying on the upper platform from
    # the former unbounded fall. This is not a native trajectory tolerance.
    floor = bool(actual) and minimum >= actual[min(actual)][1] - .45
    dead = bool(actual) and actual[final_tick][3] <= 0 and alive[final_tick] == 0
    key = any(states == {0, 1} for states in key_states.values())
    inventory, reference = stock(log), stock(host)
    inventory_exact = bool(inventory) and inventory == reference
    series = sorted((tick, count) for (tick, name), count in inventory.items() if name == fnv('HDKEY1'))
    changes = [row for i, row in enumerate(series) if i == 0 or row[1] != series[i - 1][1]]
    keys_earned = [count for _, count in changes] == [0, 1, 2]
    result = dict(passed=bool(actual) and not mismatches and floor and dead and key
                  and inventory_exact and keys_earned
                  and len(restores) == 1 and last['room'] == 'FUNNEL' and int(last['score']) == 10500
                  and int(last['lives']) == 3 and int(last['deaths']) == 0
                  and 'MR64 DONE ok guard component ' in text,
                  guard_rows=len(actual), actor_position_health_tolerance=.000051,
                  minimum_guard_y=minimum, upper_platform_band=.45, stayed_on_upper_platform=floor,
                  guard_dead=dead, host_hidden_key_disabled=key, in_rom_restore=restores,
                  inventory_rows=len(inventory), inventory_exact=inventory_exact, hidden_key_transitions=changes,
                  final_room=last['room'], final_score=int(last['score']),
                  first_mismatches=sorted(mismatches)[:5])
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('entities', 'log', 'campaign', 'host'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    result = check(args.entities, args.log, args.campaign, args.host)
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result['passed'] else 1)
