#!/usr/bin/env python3
"""Compare actual RSP-bound matrices against host draw poses at capture ticks."""
import argparse
from collections import Counter
import json
import math
from pathlib import Path
import re


def rows(path):
    result={}
    for line in path.read_text().splitlines():
        if not line.startswith('MR64D '):continue
        w=line.split()[1:]
        if len(w)!=18:raise ValueError('invalid draw-matrix telemetry')
        key=tuple(map(int,w[:4]))
        if key in result:raise ValueError('duplicate draw-matrix row')
        result[key]=(int(w[4]),*map(float,w[5:]))
    return result


def check(host,rom):
    expected,actual=rows(host),rows(rom);bad=[];worst=0
    for key,row in actual.items():
        ref=expected.get(key)
        if ref is None or ref[0]!=row[0]:bad.append(key);continue
        error=max(abs(a-b) for a,b in zip(ref[1:],row[1:]));worst=max(worst,error)
        if error>.000002 or any(not math.isfinite(v) for v in row[1:]):bad.append(key)
    inspections=[tuple(map(int,x)) for x in re.findall(r'MR64 depth inspection tick=(\d+) actor=(\d+) sample=(\d+) frame=(\d+)',rom.read_text())]
    samples=Counter(actor for tick,actor,sample,frame in inspections)
    coverage=bool(samples) and all(n==3 for n in samples.values()) and all(any(k[:2]==(tick,actor) for k in actual) for tick,actor,_,_ in inspections)
    missing_frames=[frame for tick,actor,sample,frame in inspections if not (rom.parent/f"frame-{frame}.png").is_file()]
    scales=[r[1] for r in actual.values() if r[0]!=255]
    return dict(passed=bool(actual) and not bad and coverage and not missing_frames and min(scales)<=.150002 and max(scales)>1.3,
                host_rows=len(expected),actual_rows=len(actual),tolerance=.000002,max_component_error=worst,
                captures=inspections,missing_frames=missing_frames,minimum_scale=min(scales) if scales else None,maximum_scale=max(scales) if scales else None,
                first_mismatches=bad[:5],inspection_cameras_only=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('host',type=Path);p.add_argument('rom',type=Path)
    a=p.parse_args();report=check(a.host,a.rom);print(json.dumps(report,indent=2));raise SystemExit(0 if report['passed'] else 1)
