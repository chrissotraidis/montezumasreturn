#!/usr/bin/env python3
"""Read-only native hit strengths and application phases versus portable math."""
import argparse
from collections import Counter,defaultdict
import csv
import json
import math
from pathlib import Path
import struct
import subprocess


def read(path):
    with path.open() as source:return list(csv.DictReader(source))


def recipes(assets):
    actors=(assets/'actors.bin').read_bytes();combat=(assets/'combat.bin').read_bytes()
    events=(assets/'events.bin').read_bytes();program=(assets/'animprog.bin').read_bytes()
    if actors[:8] not in (b'MR64AC05',b'MR64AC06') or combat[:8]!=b'MR64CB01' or program[:8] not in (b'MR64AP01',b'MR64AP02') or events[:8]!=b'MR64EV03':raise ValueError('unsupported combat metadata')
    count=struct.unpack_from('>H',actors,8)[0];bindings=struct.unpack_from('>H',program,8)[0]
    result={}
    for i in range(count):
        at=16+124*i;name=actors[at:at+16].rstrip(b'\0').decode()
        _,flags,side,back,cue=struct.unpack_from('>HH3f',combat,16+16*i)
        delay=0.
        if flags&2:
            event=struct.unpack_from('>h',actors,at+16)[0]
            instance=struct.unpack_from('>h',events,16+80*event+10)[0]
            binding=next(16+56*b for b in range(bindings) if struct.unpack_from('>H',program,16+56*b)[0]==instance)
            first,n=struct.unpack_from('>HH',program,binding+20)
            if n!=1:raise ValueError('requires one deterministic flyer hit definition')
            lo,hi,begin=struct.unpack_from('>3f',program,16+56*bindings+24*first+4)
            if lo!=hi or lo<=0:raise ValueError('requires deterministic hit FPS')
            delay=(cue-begin)/lo
        result[name]=dict(flags=flags,side=side,back=back,delay=delay)
    return result


def check(directories,assets,probe):
    defs=recipes(assets);groups=defaultdict(list);phases=[];discarded=[];params=True
    for native in directories:
        packets=[r for r in read(native/'hits.csv') if r['message_kind']=='7' and r['after_pending']!=r['before_pending']]
        for r in packets:
            r['_run']=str(native);groups[r['ai']].append(r)
            if r['ai']=='land':params &= abs(float(r['side'])-defs[r['id']]['side'])<1e-6 and abs(float(r['back'])-defs[r['id']]['back'])<1e-6
        campaign={int(r['tick']):r for r in read(native/'campaign.csv')};previous={};used=set()
        for r in read(native/'entities.csv'):
            if not r['health']:continue
            old=previous.get(r['object']);previous[r['object']]=r
            if not old:continue
            loss=float(old['health'])-float(r['health'])
            if loss<=1e-6:continue
            candidates=[(i,p) for i,p in enumerate(packets) if i not in used and p['object']==r['object'] and int(p['tick'])<int(r['tick']) and abs(float(p['after_pending'])-loss)<2e-6]
            if not candidates:raise ValueError('native health drop has no matching pending hit')
            index,packet=max(candidates,key=lambda x:int(x[1]['tick']));used.add(index)
            receipt=int(packet['tick'])+1;end=int(r['tick'])
            elapsed=float(campaign[end]['stage_seconds'])-float(campaign[receipt]['stage_seconds'])
            expected=defs[r['id']]['delay']
            maximum_dt=max(float(campaign[t]['sim_dt']) for t in range(receipt,end+1) if t in campaign)
            phases.append(dict(run=str(native),id=r['id'],receipt=receipt,applied=end,seconds=elapsed,
                               expected=expected,passed=elapsed>=expected-.0001 and elapsed<=expected+2*maximum_dt+.0001))
        discarded.extend(dict(run=str(native),id=p['id'],receipt=int(p['tick'])+1) for i,p in enumerate(packets) if i not in used)
    results={}
    for kind,rows in groups.items():
        queries=[]
        for r in rows:
            yaw=float(r['yaw']);forward=(math.sin(yaw),0.,-math.cos(yaw))
            values=[r[k] for k in ('hx','hy','hz')]+[str(x) for x in forward]+[r[k] for k in ('ix','iy','iz')]
            values += [r['side'],r['back']] if kind=='land' else ['0','1']
            queries.append(' '.join(values)+'\n')
        process=subprocess.run([str(probe.resolve())]+(['air'] if kind=='air' else []),input=''.join(queries),text=True,capture_output=True,check=True)
        actual=list(map(float,process.stdout.split()))
        if len(actual)!=len(rows):raise ValueError('incomplete combat response')
        error=max(abs(a-float(r['after_pending'])) for a,r in zip(actual,rows))
        results[kind]=dict(samples=len(rows),max_error=error,passed=error<2e-6)
    return dict(passed=params and bool(phases) and all(r['passed'] for r in results.values()) and all(p['passed'] for p in phases),
                native_read_only=True,response_fixture=True,gameplay_positions_injected=False,authored_parameters_match=params,
                response=results,health_applications=len(phases),phase_groups={name:dict(count=sum(p['id']==name for p in phases),
                min_seconds=min(p['seconds'] for p in phases if p['id']==name),max_seconds=max(p['seconds'] for p in phases if p['id']==name)) for name in sorted({p['id'] for p in phases})},
                discarded_pending=discarded,failed_phases=[p for p in phases if not p['passed']])


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('assets',type=Path);parser.add_argument('native',nargs='+',type=Path)
    parser.add_argument('--probe',type=Path,default=Path('build/n64/combat_probe'))
    args=parser.parse_args();result=check(args.native,args.assets,args.probe)
    print(json.dumps(result,indent=2));return 0 if result['passed'] else 1


if __name__=='__main__':raise SystemExit(main())
