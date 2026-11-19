#!/usr/bin/env python3
"""Compare the C rope kernel with a bounded native no-input/contact window.

Only the initial player pose/velocity are seeded. Native parent positions
are sampled externally per frame, isolating rope dynamics from path fidelity.
This is a component comparison, not ordinary-controller progression proof.
"""
import argparse
import csv
import io
import json
import math
from pathlib import Path
import struct
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from n64.tools.mr64events import fnv


def geometry(assets, target):
    actors = (assets / 'actors.bin').read_bytes()
    events = (assets / 'events.bin').read_bytes()
    if actors[:8] != b'MR64AC06' or events[:8] != b'MR64EV03':
        raise ValueError('requires bound AC06 rope definitions')
    count, pickups, ropes = struct.unpack_from('>3H', actors, 8)
    event_count = struct.unpack_from('>H', events, 8)[0]
    parents = [struct.unpack_from('>h', events, 16 + 80 * i + 8)[0] for i in range(event_count)]
    roots = [i for i in range(event_count) if struct.unpack_from('>I', events, 16 + 80 * i)[0] == fnv(target)]
    if len(roots) != 1:
        raise ValueError('expected one named parent')
    found = []
    for i in range(ropes):
        offset = 16 + 124 * count + 32 * pickups + 48 * i
        event, flags, across, along = struct.unpack_from('>hH2f', actors, offset + 36)
        if parents[event] == roots[0]:
            found.append((*struct.unpack_from('>8f', actors, offset + 4), across, along, flags))
    if len(found) != 1 or found[0][-1] & 1:
        raise ValueError('expected one horizontal child rope')
    return found[0]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('native', type=Path)
    parser.add_argument('assets', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--target', default='BULLRING')
    parser.add_argument('--first', required=True, type=int)
    parser.add_argument('--end', required=True, type=int, help='exclusive physics tick')
    parser.add_argument('--position-tolerance', type=float, default=.001)
    parser.add_argument('--velocity-tolerance', type=float, default=.01)
    args = parser.parse_args()
    if args.end <= args.first or args.output.exists():
        parser.error('choose a nonempty window and fresh output directory')
    line = geometry(args.assets, args.target)
    players, parents = {}, {}
    for row in csv.DictReader((args.native / 'entities.csv').open()):
        t = int(row['tick'])
        if not args.first - 1 <= t <= args.end + 1:
            continue
        dest = players if row['id'] == 'PLAYER' else parents if row['id'] == args.target else None
        if dest is not None:
            if t in dest:
                raise ValueError('duplicate native object tick')
            dest[t] = row
    campaign = {int(r['tick']): r for r in csv.DictReader((args.native / 'campaign.csv').open())}
    vectors = [r for r in csv.DictReader((args.native / 'player-vectors.csv').open())
               if args.first <= int(r['tick']) < args.end]
    quiet = all(campaign[t]['locomotion'] == '5' and not campaign[t]['active_scans'] and
                all(abs(float(players[t]['controller_force_' + k])) < 1e-5 for k in 'xyz')
                for t in range(args.first, args.end))
    counts = {}
    for row in vectors:
        t = int(row['tick'])
        counts[t] = counts.get(t, 0) + 1
    contact_free = (set(counts) == set(range(args.first, args.end)) and
                    all(c == 10 for c in counts.values()) and
                    len({r['physics'] for r in vectors}) == 1 and
                    all(int(r['contacts']) == 0 for r in vectors))
    if not quiet or not contact_free:
        raise ValueError('window must contain no input, controller force or native contacts')
    args.output.mkdir(parents=True)
    seed = players[args.first]
    text = ' '.join(seed[k] for k in ('x', 'y', 'z', 'vx', 'vy', 'vz', 'orientation_yaw')) + '\n'
    text += ' '.join(str(x) for x in line) + '\n'
    for t in range(args.first, args.end):
        dt = float(campaign[t]['next_dt'])
        if any(abs(float(campaign[q]['next_dt']) - dt) > 1e-8 for q in (t - 1, t + 1)):
            raise ValueError('quadratic parent sampler requires uniform adjacent frame durations')
        text += ' '.join([str(t), str(dt), *[parents[q][k] for q in (t - 1, t, t + 1) for k in ('x', 'y', 'z')]]) + '\n'
    (args.output / 'seed-parent.txt').write_text(text)
    binary = args.output.resolve() / 'rope-motion-probe'
    subprocess.run(['clang', '-std=c2x', '-O2', '-Wall', '-Wextra', '-Werror', '-ffp-contract=off',
                    '-I' + str(ROOT / 'n64/engine'), str(ROOT / 'n64/host/rope_motion_probe.c'),
                    *[str(ROOT / 'n64/engine' / (n + '.c')) for n in ('player', 'world', 'bodies')],
                    '-o', str(binary)], check=True)
    result = subprocess.run([str(binary)], input=text, text=True, capture_output=True, check=True)
    (args.output / 'host.csv').write_text(result.stdout)
    rows = list(csv.DictReader(io.StringIO(result.stdout)))
    position = dict.fromkeys('xyz', 0.)
    velocity = dict.fromkeys(('vx', 'vy', 'vz'), 0.)
    finite = True
    for row in rows:
        reference = players[int(row['tick'])]
        for errors in (position, velocity):
            for key in errors:
                a, b = float(row[key]), float(reference[key])
                finite &= math.isfinite(a) and math.isfinite(b)
                errors[key] = max(errors[key], abs(a - b))
    complete = [int(r['tick']) for r in rows] == list(range(args.first + 1, args.end + 1))
    passed = (finite and complete and max(position.values()) <= args.position_tolerance and
              max(velocity.values()) <= args.velocity_tolerance)
    report = dict(passed=passed, native=str(args.native), assets=str(args.assets),
                  first=args.first, end_exclusive=args.end, rows=len(rows), native_substeps=len(vectors),
                  contact_free=contact_free, no_input=quiet, parent_supplied=True,
                  initial_player_state_seeded=True, position_error=position, velocity_error=velocity,
                  position_tolerance=args.position_tolerance, velocity_tolerance=args.velocity_tolerance)
    (args.output / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))
    return 0 if passed else 1


if __name__ == '__main__':
    raise SystemExit(main())
