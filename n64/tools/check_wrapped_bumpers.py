#!/usr/bin/env python3
"""Check the converted FUNNEL pair, ordinary launch, cues and airborne restore."""
import argparse
import csv
import json
from pathlib import Path
import re
import struct
from check_bumpers import check as check_bumpers
from check_inventory import stock
from mr64events import fnv


def check(assets, host, rom, campaign, expected_score=11000):
    bumper = check_bumpers(assets, host, rom)
    manifest = json.loads((assets / 'manifest.json').read_text())
    events = (assets / 'events.bin').read_bytes()
    data = (assets / 'bumpers.bin').read_bytes()
    count = struct.unpack_from('>H', data, 8)[0]
    records = []
    for i in range(count):
        event, mode, value = struct.unpack_from('>HHf', data, 16 + 44 * i)
        room = struct.unpack_from('>h', events, 16 + 80 * event + 4)[0]
        if manifest['rooms'][room]['room'] == 'FUNNEL':
            records.append((event, mode, value))
    funnel = {r[0] for r in records}
    launches = [h for h in bumper['hits'] if h['event'] in funnel and h['vy'] > 20]
    inventory, reference = stock(rom), stock(host)
    inventory_exact = bool(inventory) and inventory == reference
    series = sorted((tick, value) for (tick, name), value in inventory.items() if name == fnv('HDKEY1'))
    changes = [row for i, row in enumerate(series) if i == 0 or row[1] != series[i - 1][1]]
    rows = list(csv.DictReader(campaign.open()))
    last = rows[-1]
    position = 0
    route = ('FUNNEL', 'ELBOW', 'MCEAST')
    start = launches[0]['tick'] if launches else len(rows) + 1
    for row in rows:
        if int(row['tick']) >= start and position < len(route) and row['room'] == route[position]:
            position += 1
    restores = bumper['in_rom_restore']
    earned_restore = (len(restores) == 1 and restores[0][2] in funnel and restores[0][3] > 0
                      and any(h['tick'] == restores[0][0] and h['event'] == restores[0][2] for h in launches))
    host_ticks = [int(t) for t in re.findall(r'^MR64 snapshot restored tick=(\d+)', host.read_text(), re.M)]
    passed = (bumper['passed'] and len(records) == 2 and all(mode == 1 and value < 0 for _, mode, value in records)
              and bool(launches) and inventory_exact and [value for _, value in changes] == [0, 1, 2]
              and position == len(route) and earned_restore and len(host_ticks) == 6
              and any(t > start for t in host_ticks) and last['room'] == 'MCEAST' and int(last['score']) == expected_score
              and int(last['lives']) == 3 and int(last['deaths']) == 0)
    return dict(passed=passed, converted_bumpers=count, funnel_records=records, launches=launches,
                inventory_rows=len(inventory), inventory_exact=inventory_exact, hidden_key_transitions=changes,
                route_complete=position == len(route), earned_bumper_restore=earned_restore,
                host_restore_ticks=host_ticks, expected_score=expected_score, observed_score=int(last['score']), bumper=bumper)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('assets', 'host', 'rom', 'campaign'):
        parser.add_argument(name, type=Path)
    parser.add_argument('--expected-score',type=int,default=11000)
    args = parser.parse_args()
    result = check(args.assets, args.host, args.rom, args.campaign, args.expected_score)
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result['passed'] else 1)
