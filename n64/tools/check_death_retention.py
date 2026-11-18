#!/usr/bin/env python3
"""Replay observed native final HIT/death clocks through the portable controller.

Response fixture: observed clip transitions and dt are queries, never injected
positions or gameplay evidence. Full ares replay supplies gameplay proof.
"""
import argparse
import csv
import json
import os
from pathlib import Path
import subprocess


def check(native, assets, probe):
    manifest = json.loads((assets / 'manifest.json').read_text())
    bindings = [b for b in manifest['animation_programs']['instances']
                if any(r['role'] == 4 and r['name'] == 'BALOUCH' for r in b['roles'])]
    if not bindings or any(any(r['role'] == 5 for r in b['roles']) for b in bindings):
        raise ValueError('expected native eagle HIT with no authored death definition')
    clocks = {int(r['tick']): float(r['sim_dt']) for r in csv.DictReader((native / 'campaign.csv').open())}
    deaths = {}
    for row in csv.DictReader((native / 'entities.csv').open()):
        if row['id'].startswith('EAGLEX') and float(row['health']) <= 0:
            deaths.setdefault(row['id'], int(row['tick']))
    if set(deaths) != {"EAGLEX1", "EAGLEX2"}:
        raise ValueError("missing native eagle deaths")
    observed = {}
    for row in csv.DictReader((native / 'animation.csv').open()):
        if row['id'] in deaths and row['node'] == '0':
            observed.setdefault(row['id'], []).append(row)
    results = []
    for name, death in deaths.items():
        rows = observed[name]
        # Final contiguous HIT selection, including all callbacks after health zero.
        begin = len(rows)-1
        while begin > 0 and rows[begin-1]['current'] == 'BALOUCH':
            begin -= 1
        rows = rows[begin:]
        if rows[0]['current'] != 'BALOUCH' or float(rows[0]['current_frame']) != 0:
            raise ValueError('missing observed HIT selection')
        if sum(int(r['tick']) >= death for r in rows) != 20:
            raise ValueError('incomplete native remaining lifetime')
        commands = []
        for index, row in enumerate(rows):
            # Native callback caches consume the previous campaign row's sim_dt.
            dt = clocks[int(rows[index-1]['tick'])] if index else .024
            commands.append(f"{5 if int(row['tick']) > death else 4} {dt:.9g} 0 1\n")
        for binding in bindings:
            env = dict(os.environ, MR64_ANIM_INSTANCE=str(binding['instance']))
            output = subprocess.run([str(probe.resolve()), str((assets/'animations.bin').resolve()),
                                     str((assets/'animprog.bin').resolve())], env=env,
                                    input=''.join(commands), text=True, capture_output=True, check=True)
            actual = [list(map(float, line.split())) for line in output.stdout.splitlines()]
            if len(actual) != len(rows):
                raise ValueError('incomplete portable response')
            error = max(abs(a[2]-float(r['current_frame'])) for a,r in zip(actual,rows))
            stable = len({(a[0],a[1],a[4]) for a in actual}) == 1
            results.append(dict(native_id=name, instance=binding['instance'], health_zero_tick=death,
                                callbacks=len(rows), death_callbacks=20, max_frame_error=error,
                                stable_clip_definition_revision=stable, passed=error <= .00002 and stable))
    return dict(passed=bool(results) and all(r['passed'] for r in results), response_fixture=True,
                native_read_only=True, gameplay_positions_injected=False, tolerance=.00002, results=results)


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('native',type=Path);p.add_argument('assets',type=Path);p.add_argument('probe',type=Path)
    a=p.parse_args(); report=check(a.native,a.assets,a.probe)
    print(json.dumps(report,indent=2));raise SystemExit(0 if report['passed'] else 1)
