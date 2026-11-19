#!/usr/bin/env python3
"""Check timed maze traversal, both consuming locks and the earned ring restore."""
import argparse
import csv
import json
import math
from pathlib import Path
import re
import struct
from check_inventory import stock
from mr64events import fnv

NAMES = ('KEY1', 'KEY2', 'RING', 'HDKEY1', 'HDKEY2')


def changes(inventory, name):
    series = sorted((tick, count) for (tick, ident), count in inventory.items() if ident == fnv(name))
    return [row for i, row in enumerate(series) if i == 0 or row[1] != series[i - 1][1]]


def check(assets, host, rom, entities, campaign):
    expected, actual = stock(host), stock(rom)
    counts_exact = bool(expected) and expected == actual
    hidden, ring, skull = (changes(actual, name) for name in ('HDKEY1', 'RING', 'SKEY'))
    inventory = (assets / 'inventory.bin').read_bytes()
    items, pickups, gates, _ = struct.unpack_from('>4H', inventory, 8)
    names = struct.unpack_from('>' + str(items) + 'I', inventory, 16)
    key_item = names.index(fnv('HDKEY1'))
    key_gates = {event for event, item, quantity, consume in struct.iter_unpack(
        '>4H', inventory[16 + 4 * items + 4 * pickups:])
        if item == key_item and quantity == 1 and consume == 1}
    rows = list(csv.DictReader(campaign.open()))
    maze_ticks = {int(row['tick']) for row in rows if row['room'] == 'MAZER'}
    by_id = {fnv(name): name for name in NAMES}
    expected_targets, actual_targets = {}, {}
    for row in csv.DictReader(entities.open()):
        tick = int(row['tick'])
        if tick not in maze_ticks or row['home_room'] != 'MAZER' or row['id'] not in NAMES:
            continue
        expected_targets.setdefault((tick, row['id']), []).append(
            (int(row['active']), *(float(row[k]) for k in ('x', 'y', 'z'))))
    entered, restores = {}, []
    for line in rom.read_text().splitlines():
        if line.startswith('MR64R '):
            _, tick, name, enabled, x, y, z = line.split()
            actual_targets.setdefault((int(tick), by_id[int(name, 16)]), []).append(
                (int(enabled), float(x), float(y), float(z)))
        elif line.startswith('MR64G '):
            _, tick, event, inside = line.split()
            if int(event) in key_gates and int(inside):
                entered.setdefault(int(tick), set()).add(int(event))
        match = re.fullmatch(r'MR64 inventory snapshot tick=(\d+) bytes=(\d+)', line)
        if match:
            restores.append(tuple(map(int, match.groups())))
    target_mismatches, maximum_error = [], 0.0
    for key in expected_targets.keys() | actual_targets.keys():
        a = sorted(expected_targets.get(key, ()), key=lambda r: r[1:])
        b = sorted(actual_targets.get(key, ()), key=lambda r: r[1:])
        if len(a) != len(b):
            target_mismatches.append(key)
            continue
        for reference, observed in zip(a, b):
            error = max(abs(x - y) for x, y in zip(reference[1:], observed[1:]))
            maximum_error = max(maximum_error, error)
            if reference[0] != observed[0] or not all(math.isfinite(v) for v in observed[1:]) or error > .000051:
                target_mismatches.append(key)
    targets_exact = bool(actual_targets) and not target_mismatches
    hidden_order = [count for _, count in hidden] == [0, 1, 2, 1, 0]
    drops = hidden[3:] if hidden_order else []
    drop_gates = [entered.get(tick, set()) for tick, _ in drops]
    consumed_in_zones = (len(drop_gates) == 2 and all(drop_gates)
                         and len(set().union(*drop_gates)) >= 2)
    restored_after_consumption = (len(restores) == 1 and hidden_order and restores[0][0] == hidden[3][0]
                                  and restores[0][1] > 0 and restores[0][0] in entered)
    host_restores = [int(t) for t in re.findall(r'^MR64 snapshot restored tick=(\d+)', host.read_text(), re.M)]
    independent_restores = (len(host_restores) == 6 and hidden_order
                            and any(hidden[3][0] < t < hidden[4][0] for t in host_restores)
                            and any(t > hidden[4][0] for t in host_restores))
    key1 = [r[2] for (_, name), values in actual_targets.items() if name == 'KEY1'
            for r in values if abs(r[1] - 53.415) < .12]
    key2 = [r[2] for (_, name), values in actual_targets.items() if name == 'KEY2'
            for r in values if abs(r[1] - 54.440) < .12]
    ring_enabled = sorted({r[0] for (_, name), values in actual_targets.items() if name == 'RING' for r in values})
    raised = (bool(key1 and key2) and min(key1) < 16.0 and min(key2) < 16.5
              and max(key1) > 17.55 and max(key2) > 17.65)
    start = hidden[2][0] if hidden_order else len(rows) + 1
    route = ('FUNNEL', 'ELBOW', 'MCEAST', 'LILINK', 'BOPPER', 'BALL', 'BEACH',
             'MZENTER', 'MZRIGHT', 'MZT', 'MZEXIT', 'MAZER')
    position = 0
    for row in rows:
        if int(row['tick']) >= start and position < len(route) and row['room'] == route[position]:
            position += 1
    maze_entry = next((i for i, row in enumerate(rows) if row['room'] == 'MZRIGHT'), len(rows))
    health = [float(row['health']) for row in rows[maze_entry:]]
    no_maze_damage = bool(health) and max(health) - min(health) <= .0001
    last = rows[-1]
    ending = (last['room'] == 'MAZER' and int(last['score']) == 11000 and int(last['treasure']) == 12
              and int(last['lives']) == 3 and int(last['deaths']) == 0
              and 57.5 < float(last['player_x']) < 58.2 and float(last['player_y']) > 16.5)
    passed = (counts_exact and hidden_order and [n for _, n in ring] == [0, 1]
              and [n for _, n in skull] == [0, 1, 0] and consumed_in_zones
              and restored_after_consumption and independent_restores and targets_exact
              and raised and ring_enabled == [0, 1] and position == len(route) and no_maze_damage and ending
              and 'MR64 DONE ok ring component ' in rom.read_text())
    return dict(passed=passed, inventory_rows=len(actual), inventory_exact=counts_exact,
                hidden_key_transitions=hidden, ring_transitions=ring, skull_key_transitions=skull,
                consuming_key_gates=sorted(key_gates), consumed_in_zones=consumed_in_zones,
                gate_events_on_consumption=[sorted(events) for events in drop_gates],
                in_rom_restore=restores, restored_after_first_consumption=restored_after_consumption,
                host_restore_ticks=host_restores, independent_post_consumption_restores=independent_restores,
                target_rows=sum(map(len, actual_targets.values())), target_parity=targets_exact,
                target_max_error=maximum_error, target_mismatches=target_mismatches[:5],
                keyhole_max_y=[max(key1, default=None), max(key2, default=None)],
                ring_active_states=ring_enabled, route_complete=position == len(route),
                no_maze_damage=no_maze_damage, final_health=health[-1] if health else None, ending=ending)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('assets', 'host', 'rom', 'entities', 'campaign'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    result = check(args.assets, args.host, args.rom, args.entities, args.campaign)
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result['passed'] else 1)
