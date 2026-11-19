#!/usr/bin/env python3
"""Native callback scales, initial depths and part topology versus portable data."""
import argparse
from collections import Counter,defaultdict
import csv
import json
from pathlib import Path
import struct
import subprocess


def read(path):
    with path.open() as source:return list(csv.DictReader(source))


def models(assets):
    actors=(assets/'actors.bin').read_bytes();events=(assets/'events.bin').read_bytes();objects=(assets/'objects.bin').read_bytes()
    if actors[:8] not in (b'MR64AC05',b'MR64AC06') or events[:8]!=b'MR64EV03' or objects[:8]!=b'MR64OB06':raise ValueError('requires current depth metadata')
    count=struct.unpack_from('>H',actors,8)[0];model_count=struct.unpack_from('>H',objects,8)[0]
    result={}
    for i in range(count):
        record=16+124*i;name=actors[record:record+16].rstrip(b'\0').decode()
        if not name:continue
        event=struct.unpack_from('>h',actors,record+16)[0];instance=struct.unpack_from('>h',events,16+80*event+10)[0]
        model=struct.unpack_from('>h',objects,16+24*model_count+288*instance)[0];meta=16+24*model
        nodes=struct.unpack_from('>H',objects,meta+8)[0];offset=struct.unpack_from('>I',objects,meta+12)[0]
        depths=Counter(objects[offset+64*n+5] for n in range(nodes) if objects[offset+64*n+5]!=255)
        initial=struct.unpack_from('>f',actors,record+100)[0]
        target,period=struct.unpack_from('>2f',actors,record+104)
        result[name]=dict(initial=initial,target=target,period=period,depths=depths)
    return result


def check(native,initial,assets,probe):
    data=models(assets);raw=read(native/'scales.csv');rows=[r for r in raw if r['id'] in data]
    if not rows:raise ValueError('no matching native body callbacks')
    if any(r['curve']!='pulse' for r in rows):raise ValueError('unimplemented callback curve')
    inputs=''.join(f"{r['depth']} {r['threshold']}\n" for r in rows)
    output=subprocess.run([str(probe.resolve())],input=inputs,text=True,capture_output=True,check=True)
    actual=list(map(float,output.stdout.split()))
    if len(actual)!=len(rows):raise ValueError('incomplete probe response')
    error=max(abs(a-float(r['sx'])) for a,r in zip(actual,rows))
    uniform=all(r['sx']==r['sy']==r['sz'] and all(float(r[a])==0 for a in ('tx','ty','tz')) for r in rows)
    groups=defaultdict(list)
    for r in rows:groups[r['id'],r['object'],r['tick'],r['threshold']].append(r)
    topology=[];seen=set()
    for key,samples in groups.items():
        name=key[0]
        if name in seen:continue
        hist=Counter(int(r['depth']) for r in samples);roots=hist[0]
        if not roots:continue
        expected=Counter({k:v*roots for k,v in data[name]['depths'].items()})
        topology.append(dict(id=name,parts=sum(data[name]['depths'].values()),native_calls=len(samples),passed=hist==expected));seen.add(name)
    defaults=[];seen=set()
    for r in read(initial/'entities.csv'):
        name=r['id']
        if name not in data or name in seen or not r.get('body_ae'):continue
        seen.add(name);depth=float(r['body_ae']);expected=data[name]['initial'];pulse=bool(int(r['body_flags'],16)&8)
        defaults.append(dict(id=name,native_initial=depth,converted_initial=expected,pulse=pulse,passed=depth==expected and pulse))
    campaign={int(r['tick']):r for r in read(native/'campaign.csv')}
    elapsed={};previous={};tween_inputs=[];tween_expected=[]
    for r in read(native/'entities.csv'):
        name=r['id']
        if name not in data or not r.get('health') or float(r['health'])>0 or not r.get('body_ae'):continue
        d=data[name];target=d['target'];period=d['period'];value=float(r['body_ae'])
        if period<=0 or float(r['body_b2'])!=target:continue
        key=name,r['object']
        if value!=previous.get(key,d['initial']):elapsed[key]=elapsed.get(key,0)+float(campaign[int(r['tick'])]['sim_dt'])
        previous[key]=value
        tween_inputs.append(f"{d['initial']} {target} {period} {elapsed.get(key,0)}\n");tween_expected.append(value)
    threshold_error=0
    if tween_inputs:
        response=subprocess.run([str(probe.resolve()),'threshold'],input=''.join(tween_inputs),text=True,capture_output=True,check=True)
        values=list(map(float,response.stdout.split()))
        if len(values)!=len(tween_expected):raise ValueError('incomplete threshold response')
        threshold_error=max(abs(a-b) for a,b in zip(values,tween_expected))
    return dict(passed=error<.000002 and threshold_error<.00005 and uniform and all(x['passed'] for x in topology) and len(defaults)==9 and all(x['passed'] for x in defaults),
                native_read_only=True,response_fixture=True,gameplay_positions_injected=False,callback_samples=len(rows),nonunit_samples=sum(float(r['sx'])!=1 for r in rows),max_scale_error=error,
                uniform_at_part_origin=uniform,tween_samples=len(tween_expected),max_threshold_error=threshold_error,
                part_topology=topology,initial_actor_depths=defaults)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('native',type=Path);p.add_argument('initial',type=Path);p.add_argument('assets',type=Path)
    p.add_argument('--probe',type=Path,default=Path('build/n64/body_depth_probe'))
    a=p.parse_args();report=check(a.native,a.initial,a.assets,a.probe);print(json.dumps(report,indent=2));raise SystemExit(0 if report['passed'] else 1)
