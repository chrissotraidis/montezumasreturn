#!/usr/bin/env python3
"""Independently verify audio attempts against reported active windows and dt.

This checks portable scheduler semantics in actual gameplay, not the original
engine's global random sequence or native PCM identity.
"""
import argparse
from collections import Counter,defaultdict
import json
from pathlib import Path
import re
import struct


def f32(x):return struct.unpack('>f',struct.pack('>f',x))[0]


def check(assets,replay,log):
    raw=(assets/'effects.bin').read_bytes()
    if raw[:8]!=b'MR64FX02':raise ValueError('requires integer-chance effects metadata')
    samples,cues,players,objects,animations,count=struct.unpack_from('>6H',raw,8)
    offset=24+16*samples+28*cues+4*players+8*objects+8*animations
    defs=[struct.unpack_from('>HHfIff',raw,offset+20*i) for i in range(count)]
    source=replay.read_bytes()
    if source[:8]!=b'MR64RP01':raise ValueError('not an input replay')
    ticks=struct.unpack_from('>I',source,8)[0]
    text=log.read_text();active_changes=defaultdict(list);actual={}
    for tick,index,on in re.findall(r'MR64SA (\d+) (\d+) ([01])',text):active_changes[int(tick)].append((int(index),bool(int(on))))
    for tick,index,attempts,products,rng,timer in re.findall(r'MR64SF (\d+) (\d+) (\d+) (\d+) (\d+) ([-\d.]+)',text):
        key=(int(tick),int(index))
        if key in actual:raise ValueError('duplicate factory state')
        actual[key]=(int(attempts),int(products),int(rng),float(timer))
    state=[dict(timer=d[4],rng=i+1,attempts=0,products=0,on=False) for i,d in enumerate(defs)]
    expected={};births=Counter()
    for tick in range(1,ticks+1):
        dt=struct.unpack_from('>f',source,12+6*(tick-1))[0]
        for index,on in active_changes[tick]:
            if index>=count:raise ValueError('unknown factory activation')
            state[index]['on']=on
        for index,(event,cue,period,chance,delay,life) in enumerate(defs):
            s=state[index]
            if not s['on']:continue
            s['timer']=f32(s['timer']-dt);before=s['attempts']
            while s['timer']<0:
                s['timer']=f32(s['timer']+period);s['attempts']+=1
                produce=True
                if chance:
                    s['rng']=(s['rng']*1664525+1013904223)&0xffffffff
                    produce=(s['rng']>>8)%chance==0
                if produce:s['products']+=1;births[tick,event,cue]+=1
            if before!=s['attempts']:expected[tick,index]=(s['attempts'],s['products'],s['rng'],s['timer'])
    mismatch=[];worst=0
    for key in expected.keys()|actual.keys():
        x,y=expected.get(key),actual.get(key)
        if x is None or y is None:mismatch.append(key);continue
        error=abs(x[3]-y[3]);worst=max(worst,error)
        if x[:3]!=y[:3] or error>.000002:mismatch.append(key)
    audible=Counter(tuple(map(int,row)) for row in re.findall(r'MR64 sfx tick=(\d+) reason=factory owner=(\d+) cue=(\d+)',text))
    unexpected={str(key):n for key,n in audible.items() if n>births[key]}
    summary=re.findall(r'MR64 sound factories attempts=(\d+) products=(\d+) lineage_resets=(\d+)',text)
    attempts=sum(s['attempts'] for s in state);products=sum(s['products'] for s in state)
    consistent=bool(summary) and tuple(map(int,summary[-1][:2]))==(attempts,products)
    return dict(passed=bool(actual) and not mismatch and not unexpected and consistent and bool(audible),
                reported_activation_windows=True,native_rng_or_pcm_parity_claimed=False,
                factories=count,input_ticks=ticks,attempt_rows=len(actual),attempts=attempts,products=products,
                audible_products=sum(audible.values()),max_timer_error=worst,
                first_mismatches=sorted(mismatch)[:5],unexpected_cues=unexpected)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('assets',type=Path);p.add_argument('replay',type=Path);p.add_argument('log',type=Path)
    a=p.parse_args();report=check(a.assets,a.replay,a.log);print(json.dumps(report,indent=2));raise SystemExit(0 if report['passed'] else 1)
