#!/usr/bin/env python3
"""Compare production C capsule poses with a contiguous native room window.

Instances and anonymous native objects map in authored/census order. This
isolates path clocks and transforms; controller/contact evidence is separate.
"""
import argparse
import csv
import io
import json
import math
from pathlib import Path
import struct
import subprocess

ROOT = Path(__file__).resolve().parents[2]


def check(native, assets, output, room, position_tolerance, matrix_tolerance, entity_id="", backward=False):
    raw = (assets / 'objects.bin').read_bytes()
    if raw[:8] != b'MR64OB06':
        raise ValueError('requires OB06 instances')
    models, count = struct.unpack_from('>HH', raw, 8)
    instances = []
    for i in range(count):
        at = 16 + models*24 + i*288
        if struct.unpack_from('>I', raw, at+44)[0] == 1 and struct.unpack_from('>I', raw, at+48)[0] == 7:
            instances.append((i, raw[at:at+288]))
    series = {}
    for row in csv.DictReader((native / 'entities.csv').open()):
        if row['home_room'] == room and row['id'] == entity_id and row.get('m00') and row['x']:
            series.setdefault(row['object'], []).append(row)
    if not instances or len(instances) != len(series):
        raise ValueError('native/converter conveyor instance count differs')
    ticks = [int(r['tick']) for r in next(iter(series.values()))]
    if ticks != list(range(ticks[0], ticks[-1]+1)):
        raise ValueError('native window must be contiguous')
    if any([int(r['tick']) for r in rows] != ticks for rows in series.values()):
        raise ValueError('missing/duplicate conveyor samples')
    campaign = {int(r['tick']): r for r in csv.DictReader((native / 'campaign.csv').open())}
    output.mkdir(parents=True, exist_ok=False)
    binary = output.resolve() / 'conveyor-probe'
    subprocess.run(['clang', '-std=c2x', '-O2', '-Wall', '-Wextra', '-Werror', '-ffp-contract=off',
                    '-I'+str(ROOT/'n64/engine'), str(ROOT/'n64/host/conveyor_probe.c'),
                    *[str(ROOT/'n64/engine'/(n+'.c')) for n in ('bodies', 'world', 'player')],
                    '-o', str(binary)], check=True)
    # Clock remains at the authored start throughout inactive ticks.
    direction = 2 if backward else 1
    results = []
    for (index, instance), (identity, observed) in zip(instances, series.items()):
        path = output / f'instance-{index}.bin'
        values = struct.unpack('>hh71I', instance)
        path.write_bytes(struct.pack('<hh71I', *values))
        steps = '0 .016 0\n' + ''.join(
            f"{t} {campaign[t-1]['next_dt']} {direction if row['active']=='1' else 0}\n"
            for t,row in zip(ticks,observed))
        completed = subprocess.run([str(binary), str(path)], input=steps, text=True, capture_output=True, check=True)
        (output / f'instance-{index}.csv').write_text(completed.stdout)
        actual = list(csv.DictReader(io.StringIO(completed.stdout)))
        expected_start = struct.unpack_from('>f', instance, 64)[0]
        if struct.pack('>f', float(actual[0]['distance'])) != struct.pack('>f', expected_start):
            raise ValueError('inactive conveyor clock advanced')
        actual = actual[1:]
        if len(actual) != len(observed):
            raise ValueError('C sample count differs')
        pmax = mmax = 0.
        for a, b in zip(actual, observed):
            if int(a['tick']) != int(b['tick']):
                raise ValueError('C/native tick mismatch')
            keys = ('x','y','z', *[f'm{i}{j}' for i in range(3) for j in range(3)])
            if any(not math.isfinite(float(row[k])) for row in (a,b) for k in keys):
                raise ValueError('nonfinite C/native transform')
            pmax = max(pmax, *(abs(float(a[k])-float(b[k])) for k in ('x','y','z')))
            # Native matrix is column-major; production xforms are row-major.
            mmax = max(mmax, *(abs(float(a[f'm{i}{j}'])-float(b[f'm{j}{i}'])) for i in range(3) for j in range(3)))
        results.append(dict(instance=index, native_object=identity, samples=len(actual),
                            max_position_error=pmax, max_matrix_error=mmax,
                            passed=pmax <= position_tolerance and mmax <= matrix_tolerance))
    report = dict(native=str(native), assets=str(assets), first_tick=ticks[0], last_tick=ticks[-1],
                  samples=sum(r['samples'] for r in results), position_tolerance=position_tolerance,
                  matrix_tolerance=matrix_tolerance, objects=results, passed=all(r['passed'] for r in results))
    (output/'result.json').write_text(json.dumps(report, indent=2)+'\n')
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('native', 'assets', 'output'):
        parser.add_argument(name, type=Path)
    parser.add_argument('--room', default='CONVOY')
    parser.add_argument('--entity-id', default='', help='ID shared by the observed platforms')
    parser.add_argument('--backward', action='store_true', help='the entering action reversed these conveyors')
    parser.add_argument('--position-tolerance', type=float, default=.001)
    parser.add_argument('--matrix-tolerance', type=float, default=.0001)
    args = parser.parse_args()
    report = check(args.native, args.assets, args.output, args.room, args.position_tolerance, args.matrix_tolerance, args.entity_id, args.backward)
    print(json.dumps(report, indent=2))
    return 0 if report['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
