#!/usr/bin/env python3
"""Verify earned keys, drowning recovery, ROM restores and actual wheel motion."""
import argparse
import csv
import json
import math
from pathlib import Path
import re
from check_inventory import stock
from check_swimming import orientation as angular_rows,vitals
from mr64events import fnv


def check(host,rom,entities,campaign):
    expected,actual=stock(host),stock(rom)
    bad=[k for k in expected.keys()|actual.keys() if expected.get(k)!=actual.get(k)]
    transitions={}
    for name in ('SKEY','HDKEY1','RING','WATKEY'):
        series=sorted((tick,count) for (tick,ident),count in actual.items() if ident==fnv(name))
        transitions[name]=[(t,c) for i,(t,c) in enumerate(series) if not i or series[i-1][1]!=c]
    ordered=all([c for _,c in transitions[name]]==counts for name,counts in
                (('SKEY',[0,1,0]),('HDKEY1',[0,1,2,1,0]),('RING',[0,1]),('WATKEY',[0,1,0])))
    host_wheel={int(r['tick']):(int(r['active']),*[float(r[k]) for k in ('x','y','z')])
                for r in csv.DictReader(entities.open()) if r['id']=='WATWHEEL'}
    wheel={}
    for line in rom.read_text().splitlines():
        if not line.startswith('MR64Z '):continue
        _,tick,ident,enabled,x,y,z=line.split()
        if int(ident,16)!=fnv('WATWHEEL'):continue
        if int(tick) in wheel:raise ValueError('duplicate water-wheel target')
        wheel[int(tick)]=(int(enabled),float(x),float(y),float(z))
    pose_bad=[]
    for t in host_wheel.keys()|wheel.keys():
        a,b=host_wheel.get(t),wheel.get(t)
        if a is None or b is None or a[0]!=b[0] or any(not math.isfinite(x) or not math.isfinite(y) or abs(x-y)>.000051 for x,y in zip(a[1:],b[1:])):
            pose_bad.append(t)
    start=wheel[min(wheel)][1] if wheel else None
    end=wheel[max(wheel)][1] if wheel else None
    movement=[t for t,v in sorted(wheel.items()) if start is not None and abs(v[1]-start)>.0002]
    consumed=transitions['WATKEY'][-1][0] if ordered else None
    consumed_before_motion=ordered and bool(movement) and consumed<=movement[0]
    wheel_open=consumed_before_motion and end<86 and start-end>2.7

    rows=list(csv.DictReader(campaign.open()));by_tick={int(r['tick']):r for r in rows}
    angles=angular_rows(rom);water=vitals(rom);ticks=set(by_tick)
    telemetry_complete=ticks==set(range(1,len(rows)+1)) and set(angles)==ticks and set(water)==ticks
    telemetry_complete&=all(all(math.isfinite(v) for v in a[:4]) and a[4] in (0,2,3) for a in angles.values())
    telemetry_complete&=all(all(math.isfinite(v) and 0<=v<=1 for v in a) for a in water.values())
    inventory_complete={t for t,_ in actual}==ticks and len({n for _,n in actual})==7 and len(actual)==7*len(rows)
    # TANK's WATKEY gate schedules the wheel's path message after 0.5 s
    # (events action 102). Check its elapsed delay within one replay tick.
    delay=quantum=None
    if consumed_before_motion:
        delay=float(by_tick[movement[0]]['stage_seconds'])-float(by_tick[consumed]['stage_seconds'])
        quantum=max(float(by_tick[t]['stage_seconds'])-float(by_tick[t-1]['stage_seconds'])
                    for t in range(consumed+1,movement[0]+1))
    delay_matches=delay is not None and .5-.00001<=delay<=.5+quantum+.00001
    wheel_open&=delay_matches
    tank={t:v for t,v in water.items() if by_tick[t]['room']=='TANK'}
    empty=[t for t,(air,hp) in sorted(tank.items()) if air==0 and 0<hp<1]
    refilled=[t for t,(air,hp) in sorted(tank.items()) if empty and t>empty[0] and air==1 and 0<hp<1]
    survived=bool(refilled) and all(r['lives']=='2' and r['deaths']=='1' for r in rows if r['room']=='TANK')
    orientation=[];drowning=[]
    for line in rom.read_text().splitlines():
        m=re.fullmatch(r'MR64 orientation snapshot tick=(\d+) bytes=(\d+) camera=(\S+) body=(\S+) features=(\d+)',line)
        if m:orientation.append((int(m[1]),int(m[2]),float(m[3]),float(m[4]),int(m[5])))
        m=re.fullmatch(r'MR64 drowning snapshot tick=(\d+) bytes=(\d+) health=(\S+) air=(\S+)',line)
        if m:drowning.append((int(m[1]),int(m[2]),float(m[3]),float(m[4])))
    restored=len(orientation)==1 and orientation[0][1]>0 and abs(orientation[0][2]-orientation[0][3])>.1 and (orientation[0][4]&~16)==7
    restored&=len(drowning)==1 and drowning[0][1]>0 and 0<drowning[0][2]<1 and drowning[0][3]==0 and drowning[0][0] in empty
    if restored:
        restored=orientation[0][0] in angles and all(abs(a-b)<=2e-6 for a,b in zip(orientation[0][2:4],angles[orientation[0][0]][:2]))
        restored&=abs(drowning[0][2]-water[drowning[0][0]][1])<=2e-6
    final=rows[-1] if rows else {}
    finished='MR64 DONE ok swimming component ' in rom.read_text() and final.get('room')=='TANK' and final.get('score')=='14500'
    passed=telemetry_complete and inventory_complete and not bad and ordered and bool(wheel) and not pose_bad and wheel_open and survived and restored and finished
    return dict(passed=passed,inventory_rows=len(actual),key_transitions=transitions,
                telemetry_complete=telemetry_complete,inventory_complete=inventory_complete,
                wheel_rows=len(wheel),wheel_start_x=start,wheel_final_x=end,first_motion_tick=movement[0] if movement else None,
                consumed_before_motion=consumed_before_motion,wheel_motion_delay_seconds=delay,
                authored_motion_delay_seconds=.5,delay_matches_authored=delay_matches,
                first_depleted_tick=empty[0] if empty else None,
                first_refilled_tick=refilled[0] if refilled else None,survived_depletion=survived,
                orientation_restore=orientation,drowning_restore=drowning,
                final=final,first_inventory_mismatches=bad[:5],first_wheel_mismatches=pose_bad[:5])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('host','rom','entities','campaign'):p.add_argument(name,type=Path)
    a=p.parse_args();result=check(a.host,a.rom,a.entities,a.campaign)
    print(json.dumps(result,indent=2));raise SystemExit(0 if result['passed'] else 1)
