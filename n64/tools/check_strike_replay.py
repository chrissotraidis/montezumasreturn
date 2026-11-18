#!/usr/bin/env python3
"""Actual hit receipts, recovery immunity and delayed health in host/ROM logs."""
import argparse
from collections import Counter
import json
import math
from pathlib import Path
import struct


def rows(path):
    result=[]
    for line in path.read_text(errors='replace').splitlines():
        w=line.split()
        if w and w[0] in ('MR64HR','MR64HI','MR64HD'):
            values=list(map(float,w[1:]))
            if len(values)!=(20 if w[0]=='MR64HR' else 5):raise ValueError('malformed hit trace')
            result.append((w[0],values))
    return result


def check(host,rom,replay,require_air):
    expected,actual=rows(host),rows(rom)
    if not expected or len(expected)!=len(actual):raise ValueError('missing or incomplete hit trace')
    maximum=0.;impulse_error=0.;mismatches=[]
    for index,((a,x),(b,y)) in enumerate(zip(expected,actual)):
        if a!=b:mismatches.append(index);continue
        for k,(v,w) in enumerate(zip(x,y)):
            error=abs(v-w)
            if a=='MR64HR' and 15<=k<18:
                impulse_error=max(impulse_error,error);tolerance=.0001
            else:maximum=max(maximum,error);tolerance=.000002
            if error>tolerance:mismatches.append(index)
    raw=replay.read_bytes()
    if raw[:8]!=b'MR64RP01' or (len(raw)-12)%6:raise ValueError('invalid input recording')
    times=[0.,0.];dts=[0.,0.]
    for off in range(12,len(raw),6):
        dt=struct.unpack_from('>f',raw,off)[0];times.append(times[-1]+dt);dts.append(dt)
    latest={};counts=Counter();delays=[];formula_error=0.;health_error=0.
    for tag,v in actual:
        tick,slot=map(int,v[:2]);counts[tag]+=1
        if tag=='MR64HR':
            _,_,serial,pulse,kind,active,health,amount,pending,*rest=v
            direction,forward,impulse=rest[:3],rest[3:6],rest[6:9];side,back=rest[9:]
            dot=sum(a*b for a,b in zip(direction,forward));alignment=min(1,abs(dot))
            facing=.6+.4*alignment if kind==1 else (1-side+side*alignment)*(back if dot>=0 else 1)
            ix,iy,_=impulse;ratio=min(4,max(1,math.hypot(ix,iy)/abs(iy))) if abs(iy)>1e-6 else 4
            formula_error=max(formula_error,abs(amount-facing*(.5+(ratio-1)/6)))
            latest[slot]=(int(pulse),tick,health,pending,int(kind))
        elif tag=='MR64HD':
            pulse,health,amount=v[2:]
            old=latest.get(slot)
            if old is None or int(pulse)!=old[0]:raise ValueError('delivery without its latest receipt')
            health_error=max(health_error,abs(health-(old[2]-old[3])),abs(amount-old[3]))
            if old[4]==1 and amount>0:
                elapsed=times[tick]-times[old[1]];maximum_dt=max(dts[old[1]:tick+1])
                delays.append(dict(receipt=old[1],applied=tick,seconds=elapsed,
                                   passed=.5-.00001<=elapsed<=.5+2*maximum_dt+.00001))
    return dict(passed=not mismatches and formula_error<2e-6 and health_error<2e-6 and all(d['passed'] for d in delays) and (not require_air or bool(delays)),
                host_rows=len(expected),actual_rows=len(actual),events=dict(counts),max_component_error=maximum,
                max_impulse_error=impulse_error,max_formula_error=formula_error,max_health_error=health_error,
                delayed_applications=delays,first_mismatches=mismatches[:10],gameplay_inputs_only=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('host',type=Path);p.add_argument('rom',type=Path);p.add_argument('replay',type=Path)
    p.add_argument('--require-air',action='store_true');a=p.parse_args()
    result=check(a.host,a.rom,a.replay,a.require_air);print(json.dumps(result,indent=2))
    return 0 if result['passed'] else 1


if __name__=='__main__':raise SystemExit(main())
