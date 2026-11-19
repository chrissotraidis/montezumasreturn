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

def check(reference,assets,out,windows,tolerance,movement=False,jump_spent=False,jump_clock=0,orientation_tolerance=None,rate_tolerance=.01,vitals_tolerance=None):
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
        command += [entity[k] for k in ('vx','vy','vz')]+[initial['yaw'],entity.get('orientation_yaw_rate') or '0',str(len(expected))]
        body_pitch=entity.get('orientation_pitch') or initial['pitch']
        pitch_rate=entity.get('orientation_pitch_rate') or '0'
        mode=int(initial['locomotion']) if initial['locomotion'] in ('2','3') else 0
        seed=f'{body_pitch} {pitch_rate} {mode} {int(jump_spent)} {jump_clock} {initial["air"]} {initial["health"]}'
        run=subprocess.run(command,capture_output=True,text=True,check=True,
                           env=os.environ|{'MR64_START_FIRST':'1','MR64_CAMERA':str(camera),
                                           'MR64_FROM_SWIM_STATE':seed,'MR64_SWIM_ORIENTATION_TRACE':'1'})
        (out/(name+'-orientation.log')).write_text(run.stderr)
        (out/(name+'.log')).write_text(run.stdout)
        actual=[line.split() for line in run.stdout.splitlines() if line.startswith('MR64T ')]
        errors=[math.dist([float(v) for v in a[2:5]],[float(r[k]) for k in ('player_x','player_y','player_z')]) for a,r in zip(actual,expected)]
        maximum=max(errors,default=math.inf)
        angles=[line.split() for line in run.stderr.splitlines() if line.startswith('MR64A ')]
        angle_errors={'camera':[],'body':[],'yaw_rate':[],'pitch_rate':[]}
        if orientation_tolerance is not None:
            for observed,ref in zip(angles,expected):
                native=entities[int(ref['tick'])]
                if not native.get('orientation_pitch'):raise ValueError('native body orientation required')
                for key,a,b in (('camera',observed[2],ref['pitch']),('body',observed[3],native['orientation_pitch']),
                                ('yaw_rate',observed[4],native['orientation_yaw_rate']),('pitch_rate',observed[5],native['orientation_pitch_rate'])):
                    angle_errors[key].append(abs(float(a)-float(b)))
        maxima={k:max(v,default=None) for k,v in angle_errors.items()}
        vitals=[line.split() for line in run.stderr.splitlines() if line.startswith('MR64V ')]
        vital_errors={k:[] for k in ('air','health')}
        if vitals_tolerance is not None:
            for observed,ref in zip(vitals,expected):
                for key,value in zip(('air','health'),observed[2:4]):
                    vital_errors[key].append(abs(float(value)-float(ref[key])))
        vital_maxima={k:max(v,default=None) for k,v in vital_errors.items()}
        vitals_pass=vitals_tolerance is None or (len(vitals)==len(expected) and all(
            v is not None and math.isfinite(v) and v<=vitals_tolerance for v in vital_maxima.values()))
        angles_pass=orientation_tolerance is None or (len(angles)==len(expected) and all(
            error is not None and math.isfinite(error) and error<=(rate_tolerance if 'rate' in key else orientation_tolerance)
            for key,error in maxima.items()))
        results.append(dict(name=name,start_tick=first,end_tick=last,rows=len(actual),expected_rows=len(expected),
                            orientation_errors=maxima,orientation_passed=angles_pass,initial_swim_state=seed,
                            vital_errors=vital_maxima,vitals_passed=vitals_pass,
                            max_position_error=maximum,final_position_error=errors[-1] if errors else None,
                            initial_position=[float(initial[k]) for k in ('player_x','player_y','player_z')],
                            initial_velocity=[float(entity[k]) for k in ('vx','vy','vz')],
                            passed=len(actual)==len(expected) and angles_pass and vitals_pass and all(math.isfinite(e) and e<=tolerance for e in errors)))
    return dict(passed=bool(results) and all(r['passed'] for r in results),tolerance=tolerance,
                initialization='native pose/velocity and available body angular state; explicit held-jump/clock; static geometry',
                orientation_tolerance=orientation_tolerance,rate_tolerance=rate_tolerance,vitals_tolerance=vitals_tolerance,
                movement_inputs=movement,windows=results)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('reference','assets','out'):p.add_argument(name,type=Path)
    p.add_argument('--window',action='append',required=True,help='NAME:INITIAL_TICK:LAST_TICK')
    p.add_argument('--tolerance',type=float,default=.001)
    p.add_argument('--movement',action='store_true',help='also replay native movement/attack scans')
    p.add_argument('--jump-spent',action='store_true',help='initial held jump already used its surface impulse')
    p.add_argument('--jump-clock',type=float,default=0,help='explicit initial shared jump/stroke timer')
    p.add_argument('--orientation-tolerance',type=float,help='also require native camera/body angular agreement')
    p.add_argument('--rate-tolerance',type=float,default=.01,help='angular-rate tolerance when orientation is checked')
    p.add_argument('--vitals-tolerance',type=float,help='also compare native air and health')
    a=p.parse_args();report=check(a.reference,a.assets,a.out,a.window,a.tolerance,a.movement,a.jump_spent,a.jump_clock,a.orientation_tolerance,a.rate_tolerance,a.vitals_tolerance)
    (a.out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2));raise SystemExit(0 if report['passed'] else 1)
