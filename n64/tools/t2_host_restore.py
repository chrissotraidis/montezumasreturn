#!/usr/bin/env python3
"""Verify a host restore inside an observed mixed living/dead T2 skull state.

Keep the original recording and host evidence. If fixed checkpoints missed the
encounter, replay the exact inputs with an additional semantic checkpoint and
require every host row and recorded input to remain identical.
"""
import argparse
import csv
import hashlib
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys

SKULLS = ('SKB0', 'SKB1', 'SKB2')


def mixed_ticks(campaign, entities):
    with campaign.open() as stream:
        rooms = {int(r['tick']): r['room'] for r in csv.DictReader(stream)}
    health = {}
    with entities.open() as stream:
        for row in csv.DictReader(stream):
            if row['id'] not in SKULLS:
                continue
            value = float(row['health'])
            if not math.isfinite(value):
                raise ValueError('nonfinite skull health')
            health.setdefault(int(row['tick']), {})[row['id']] = value
    return sorted(t for t, values in health.items() if rooms.get(t) == 'SKBROOM'
                  and all(name in values for name in SKULLS)
                  and 0 < sum(values[name] <= 0 for name in SKULLS) < len(SKULLS))


def verify(folder, fixture, recording, timing):
    candidates = mixed_ticks(folder / 'host.csv', folder / 'host-entities.csv')
    if not candidates:
        raise ValueError('no mixed living/dead skull state in the host route')
    original_log = folder / 'host.log'
    restored = set(map(int, re.findall(r'MR64 snapshot restored tick=(\d+) ', original_log.read_text())))
    if restored.intersection(candidates):
        return original_log
    selected = candidates[0]
    checkpoints = sorted(restored | {selected})
    if len(checkpoints) > 32:
        raise ValueError('host snapshot checkpoint capacity exceeded')
    audit = folder / 'host-restore'
    audit.mkdir()
    env = dict(os.environ, MR64_SNAPSHOT_TICKS=','.join(map(str, checkpoints)))
    replay = folder / 'temple.bin'
    command = [sys.executable, str(Path(__file__).with_name('sim_feedback.py')), fixture,
               str(audit / 'temple.bin'), '--assets', str(folder / 'assets'),
               '--recording', str(recording), '--trace', str(audit / 'host.csv'),
               '--entities', str(audit / 'host-entities.csv'), '--inputs-from', str(replay),
               '--inputs-through', os.environ.get('MR64_MAX_TICKS', '40000'),
               '--dt-from', str(timing), '--max-ticks', os.environ.get('MR64_MAX_TICKS', '40000')]
    with (audit / 'host.log').open('w') as output:
        subprocess.run(command, env=env, stdout=output, stderr=subprocess.STDOUT, check=True)
    return audit_result(folder, audit, selected, checkpoints)


def digest(path):
    result = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            result.update(chunk)
    return result.digest()


def audit_result(folder, audit, selected, checkpoints):
    with (folder / 'host.csv').open() as stream:
        expected = list(csv.DictReader(stream))
    with (audit / 'host.csv').open() as stream:
        actual = list(csv.DictReader(stream))
    same_inputs = (folder / 'temple.bin').read_bytes() == (audit / 'temple.bin').read_bytes()
    actual_restores = set(map(int, re.findall(r'MR64 snapshot restored tick=(\d+) ',
                                             (audit / 'host.log').read_text())))
    same_entities = digest(folder / 'host-entities.csv') == digest(audit / 'host-entities.csv')
    actual_mixed = selected in mixed_ticks(audit / 'host.csv', audit / 'host-entities.csv')
    passed = (bool(expected) and expected == actual and same_inputs and same_entities
              and actual_mixed and selected in actual_restores)
    report = dict(passed=passed, selected_tick=selected, requested_checkpoints=checkpoints,
                  original_rows=len(expected), actual_rows=len(actual), all_host_fields_equal=expected == actual,
                  identical_inputs=same_inputs, all_entity_rows_equal=same_entities,
                  actual_mixed_state=actual_mixed, actual_restore=selected in actual_restores)
    (audit / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    if not passed:
        raise ValueError('semantic host restore changed the route or was not exercised')
    return audit / 'host.log'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('fixture')
    parser.add_argument('--recording', type=Path, required=True)
    parser.add_argument('--dt-from', type=Path, required=True)
    args = parser.parse_args()
    print(verify(args.folder.resolve(), args.fixture, args.recording.resolve(), args.dt_from.resolve()))


if __name__ == '__main__':
    main()
