#!/usr/bin/env python3
"""Check actual ROM residency masks, bounded payload peaks and prune audits."""
import argparse
import json
from pathlib import Path
import re
import struct


def check(level, log):
    # LV05 retains the LV04 room/link index and appends lighting metadata.
    if level[:8] not in (b'MR64LV04',b'MR64LV05'):
        raise ValueError('expected LV04/LV05 level index')
    rooms, textures = struct.unpack_from('>HH', level, 8)
    expected = {}
    for room in range(rooms):
        offset = 12 + 12 * textures + 108 * room
        name = level[offset:offset+8].rstrip(b'\0').decode()
        links = struct.unpack_from('>6h', level, offset+20)
        expected[name] = 1 << room
        for link in links:
            if link >= 0:
                expected[name] |= 1 << link
    changes = re.findall(r'MR64 residency set room=(\S+) mask=([0-9a-fA-F]{16}) change=(\d+)', log)
    if not changes:
        raise ValueError('no actual residency changes')
    for number, (name, mask, change) in enumerate(changes, 1):
        if name not in expected or int(mask, 16) != expected[name] or int(change) != number:
            raise ValueError(f'invalid current/direct-neighbour mask at change {change}: {name}/{mask}')
    caches = {}
    pattern = (r'MR64 residency cache=(\w+) bytes=(\d+) peak=(\d+) limit=(\d+) '
               r'loads=(\d+) evictions=(\d+) read_bytes=(\d+)')
    for name, *values in re.findall(pattern, log):
        values = list(map(int, values))
        caches[name] = dict(zip(('bytes','peak','limit','loads','evictions','read_bytes'), values))
        if values[0] > values[1] or values[1] > values[2] or not values[3]:
            raise ValueError(f'{name} cache exceeds its bound or was not exercised')
    if set(caches) != {'rooms','models','curves'}:
        raise ValueError('missing actual room/model/curve cache reports')
    match = re.search(r'MR64 residency textures=(\d+) texture_peak=(\d+) texture_limit=(\d+) '
                      r'retained_peak=(\d+) boundaries=(\d+) changes=(\d+)', log)
    if not match:
        raise ValueError('missing boundary/texture audit')
    current, peak, limit, retained, boundaries, count = map(int, match.groups())
    if current > peak or peak > limit or not boundaries or count != len(changes):
        raise ValueError('invalid texture or boundary audit')
    if retained > limit + sum(c['limit'] for c in caches.values()):
        raise ValueError('retained payload total exceeds cache budgets')
    if 'MR64 DONE ok' not in log or 'ASSERTION FAILED' in log:
        raise ValueError('ROM did not finish its runtime residency assertions')
    return dict(passed=True, changes=count, distinct_rooms=len({c[0] for c in changes}),
                prune_audits=boundaries, retained_payload_peak=retained,
                texture_peak=peak, caches=caches,
                scope='payload bounds; final recorder-inclusive heap proof is separate')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('assets',type=Path)
    parser.add_argument('log',type=Path)
    args=parser.parse_args()
    print(json.dumps(check((args.assets/'level.bin').read_bytes(),args.log.read_text()),indent=2))


if __name__=='__main__':
    main()
