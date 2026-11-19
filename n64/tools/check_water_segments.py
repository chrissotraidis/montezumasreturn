#!/usr/bin/env python3
"""Compare bounded native coast/jump windows from their initial position/velocity.

Movement input is opt-in. Interacting geometry must be static; this probe does
not initialize the complete native world or prove route parity.
"""
import argparse
import csv
import json
import math
import os
from pathlib import Path
import struct
import subprocess
ROOT=Path(__file__).resolve().parents[2]
from mr64rec import ACTIONS

def check(reference,assets,out,windows,tolerance,movement=False):
    rows={int(r['tick']):r for r in csv.DictReader((reference/'campaign.csv').open())}
    entities={int(r['tick']):r for r in csv.DictReader((reference/'entities.csv').open()) if r['id']=='PLAYER' and r['vy']}
    out.mkdir(parents=True,exist_ok=False)
    results=[]
    for specification in windows:
        name,first,last=specification.split(':');first,last=int(first),int(last)
        if not name.isidentifier() or last<=first:raise ValueError('invalid window')
        initial=rows[first];entity=entities[first]
        expected=[rows[t] for t in range(first+1,last+1)]
        recording=bytearray(b'MR64RP01'+struct.pack('>I',len(expected)))
        for r in expected:
            scans={scan.lower() for scan in filter(None,r['active_scans'].split(':'))}
            if not movement and scans-{'1d'}:raise ValueError('probe only supports coast and jump without --movement')
            if any(int(scan,16) not in ACTIONS for scan in scans):raise ValueError('unknown native input scan')
            held=sum(1<<ACTIONS[int(scan,16)] for scan in scans)
            recording+=struct.pack('>fH',float(r['sim_dt']),held)
        replay=out/(name+'.bin');replay.write_bytes(recording)
        camera=out/(name+'-camera.txt')
        camera.write_text('0 '+' '.join(initial[k] for k in ('player_x','player_y','player_z','yaw','pitch'))+'\n')
        command=[str(ROOT/'build/n64/sim'),str(assets/'level.bin'),str(replay),'from','1']
        command += [initial[k] for k in ('player_x','player_y','player_z')]
        command += [entity[k] for k in ('vx','vy','vz')]+[initial['yaw'],'0',str(len(expected))]
        run=subprocess.run(command,capture_output=True,text=True,check=True,
                           env=os.environ|{'MR64_START_FIRST':'1','MR64_CAMERA':str(camera)})
        (out/(name+'.log')).write_text(run.stdout)
        actual=[line.split() for line in run.stdout.splitlines() if line.startswith('MR64T ')]
        errors=[math.dist([float(v) for v in a[2:5]],[float(r[k]) for k in ('player_x','player_y','player_z')]) for a,r in zip(actual,expected)]
        maximum=max(errors,default=math.inf)
        results.append(dict(name=name,start_tick=first,end_tick=last,rows=len(actual),expected_rows=len(expected),
                            max_position_error=maximum,final_position_error=errors[-1] if errors else None,
                            initial_position=[float(initial[k]) for k in ('player_x','player_y','player_z')],
                            initial_velocity=[float(entity[k]) for k in ('vx','vy','vz')],
                            passed=len(actual)==len(expected) and all(math.isfinite(e) and e<=tolerance for e in errors)))
    return dict(passed=bool(results) and all(r['passed'] for r in results),tolerance=tolerance,
                initialization='native position/velocity/yaw/pitch; zero yaw-rate; fresh stroke clock; static geometry',
                movement_inputs=movement,windows=results)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('reference','assets','out'):p.add_argument(name,type=Path)
    p.add_argument('--window',action='append',required=True,help='NAME:INITIAL_TICK:LAST_TICK')
    p.add_argument('--tolerance',type=float,default=.001)
    p.add_argument('--movement',action='store_true',help='also replay native movement/attack scans')
    a=p.parse_args();report=check(a.reference,a.assets,a.out,a.window,a.tolerance,a.movement)
    (a.out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2));raise SystemExit(0 if report['passed'] else 1)
