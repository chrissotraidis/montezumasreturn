#!/usr/bin/env python3
"""Verify swimming state and actual opening puzzle outcomes in host/ROM traces."""
import argparse
import csv
import json
import math
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from mr64events import fnv
NAMES=('FOYAMASK','WORKSMASK','EXITUP','EXITDOWN','WATWORKS')
def water(path):
    rows={}
    for line in path.read_text().splitlines():
        if line.startswith('MR64W '):
            _,tick,air,clock,rate,mode=line.split()
            tick=int(tick)
            if tick in rows: raise ValueError('duplicate water row')
            rows[tick]=(float(air),float(clock),float(rate),int(mode))
    return rows

def orientation(path):
    rows={}
    for line in path.read_text().splitlines():
        if not line.startswith('MR64A '):continue
        _,tick,camera,body,yaw_rate,pitch_rate,mode=line.split()
        tick=int(tick)
        if tick in rows:raise ValueError('duplicate orientation row')
        rows[tick]=(float(camera),float(body),float(yaw_rate),float(pitch_rate),int(mode))
    return rows

def vitals(path):
    rows={}
    for line in path.read_text().splitlines():
        if not line.startswith('MR64V '):continue
        _,tick,air,health=line.split()
        tick=int(tick)
        if tick in rows:raise ValueError('duplicate vitals row')
        rows[tick]=(float(air),float(health))
    return rows

def check(host,rom,entities,destination='WORKS',expected_score=None):
    expected,actual=water(host),water(rom)
    host_vitals,rom_vitals=vitals(host),vitals(rom)
    vital_mismatches=[]
    for tick in host_vitals.keys()|rom_vitals.keys():
        a,b=host_vitals.get(tick),rom_vitals.get(tick)
        if a is None or b is None or any(not math.isfinite(y) or abs(x-y)>2e-6 for x,y in zip(a,b)):
            vital_mismatches.append(tick)
    host_angles,rom_angles=orientation(host),orientation(rom)
    angle_mismatches=[]
    for tick in host_angles.keys()|rom_angles.keys():
        a,b=host_angles.get(tick),rom_angles.get(tick)
        if a is None or b is None or a[4]!=b[4] or any(not math.isfinite(y) or abs(x-y)>2e-6 for x,y in zip(a[:4],b[:4])):
            angle_mismatches.append(tick)
    mismatches=[]
    for tick in expected.keys()|actual.keys():
        a,b=expected.get(tick),actual.get(tick)
        if a is None or b is None or a[3]!=b[3] or any(not math.isfinite(y) or abs(x-y)>2e-6 for x,y in zip(a[:3],b[:3])):
            mismatches.append(tick)
    by_id={fnv(n):n for n in NAMES}
    host_z={}
    for row in csv.DictReader(entities.open()):
        if row['id'] in NAMES:
            key=(int(row['tick']),row['id'])
            if key in host_z: raise ValueError('duplicate target entity')
            host_z[key]=(int(row['active']),*[float(row[k]) for k in ('x','y','z')])
    rom_z={}
    for line in rom.read_text().splitlines():
        if not line.startswith('MR64Z '): continue
        _,tick,ident,enabled,x,y,z=line.split()
        if int(ident,16) not in by_id:continue
        key=(int(tick),by_id[int(ident,16)])
        if key in rom_z: raise ValueError('duplicate ROM target')
        rom_z[key]=(int(enabled),float(x),float(y),float(z))
    z_mismatch=[]
    for key in host_z.keys()|rom_z.keys():
        a,b=host_z.get(key),rom_z.get(key)
        # Host entity rows retain four decimal places (the water state has six).
        if a is None or b is None or a[0]!=b[0] or any(not math.isfinite(y) or abs(x-y)>.000051 for x,y in zip(a[1:],b[1:])):
            z_mismatch.append(key)
    last=max(actual,default=0)
    outcomes={n:rom_z.get((last,n),[None])[0] for n in NAMES[:4]}
    pool=[r[2] for (tick,name),r in sorted(rom_z.items()) if name=='WATWORKS']
    rise=max(pool)-min(pool) if pool else 0
    modes=sorted({r[3] for r in actual.values()})
    min_air=min((r[0] for r in actual.values()),default=1)
    # Verify source-authored masks/doors, rather than a hardcoded position.
    transitions={n:sorted({r[0] for (_,name),r in rom_z.items() if name==n}) for n in NAMES[:4]}
    puzzle=outcomes==dict(FOYAMASK=0,WORKSMASK=0,EXITUP=0,EXITDOWN=1) and all(v==[0,1] for v in transitions.values())
    restored=sum(l.startswith('MR64 snapshot restored') for l in host.read_text().splitlines())
    finished='fixture finished after ' in host.read_text() and any(
        f'MR64 DONE ok {kind} component ' in rom.read_text() for kind in ('swimming','bumper','inventory','well','model-face','guard','ring'))
    campaign=[l.split() for l in rom.read_text().splitlines() if l.startswith('MR64C ')]
    if expected_score is None:
        expected_score=14500 if destination=='TANK' else 11000 if destination in ('MCEAST','MAZER') else 10500 if destination=='FUNNEL' else 8500 if destination=='HDKEE' else 5000 if destination=='DUH' else 4500 if destination=='WELL' else 2500 if destination=='MZENTER' else 1500
    ending=bool(campaign) and campaign[-1][7]==destination and int(campaign[-1][8])==expected_score and int(campaign[-1][14])==(2 if destination=='TANK' else 3)
    passage=[int(r[1]) for r in campaign if r[7]=='BENDER']
    submerged=bool(passage) and all(actual[t][3]==2 for t in passage)
    if destination=='BEACH':
        ending&=submerged and actual[last][0]>.98 and float(campaign[-1][3])>9.45
    if destination=='BALL':
        ending&=submerged and float(campaign[-1][3])>13.88 and actual[last][3]==0
    if destination=='LILINK':
        ending&=submerged and float(campaign[-1][3])>13.5 and actual[last][3]==0
    passed=finished and ending and bool(actual) and not mismatches and not angle_mismatches and not vital_mismatches and bool(rom_z) and not z_mismatch and puzzle and rise>15.9 and 2 in modes and 3 in modes and min_air<.99 and restored==6
    return dict(passed=passed,water_rows=len(actual),target_rows=len(rom_z),tolerance=2e-6,
                target_position_tolerance=.000051,modes=modes,min_air=min_air,pool_rise=rise,final_puzzle=outcomes,
                puzzle_transitions=transitions,host_restores=restored,destination=destination,
                destination_reached=ending,expected_score=expected_score,observed_score=int(campaign[-1][8]) if campaign else None,submerged_passage_rows=len(passage),passage_fully_submerged=submerged,
                orientation_rows=len(rom_angles),first_orientation_mismatches=sorted(angle_mismatches)[:5],
                vitals_rows=len(rom_vitals),first_vital_mismatches=sorted(vital_mismatches)[:5],
                first_water_mismatches=sorted(mismatches)[:5],first_target_mismatches=sorted(z_mismatch)[:5])
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('host','rom','entities'):p.add_argument(name,type=Path)
    p.add_argument('--destination',choices=('WORKS','BEACH','BALL','LILINK','MZENTER','WELL','DUH','HDKEE','FUNNEL','MCEAST','MAZER','TANK'),default='WORKS')
    p.add_argument('--expected-score',type=int)
    a=p.parse_args();report=check(a.host,a.rom,a.entities,a.destination,a.expected_score)
    print(json.dumps(report,indent=2));raise SystemExit(0 if report['passed'] else 1)
