#!/usr/bin/env python3
"""Compare constructor factory frames with native read-only world-frame fields."""
import argparse
import csv
import json
import math
from pathlib import Path


def fnv(name):
    value=0x811c9dc5
    for byte in name.upper().encode():value=((value^byte)*0x1000193)&0xffffffff
    return value


def check(native,host,names):
    rows=list(csv.DictReader(native.open()))
    actual={}
    for line in host.read_text().splitlines():
        if line.startswith("MR64FRAME "):
            words=line.split();actual[int(words[1],16)]=list(map(float,words[2:]))
    checks=[]
    for name in names:
        source=next(r for r in rows if r["id"]==name and r["world_m00"])
        expected=[float(source[f"world_m{j}{i}"]) for i in range(3) for j in range(3)]
        expected += [float(source["world_"+axis]) for axis in ("x","y","z")]
        observed=actual[fnv(name)]
        if len(observed)!=12 or not all(map(math.isfinite,observed)):raise ValueError("invalid host frame")
        error=max(abs(a-b) for a,b in zip(expected,observed))
        checks.append(dict(id=name,position_error=math.dist(expected[9:],observed[9:]),
                           max_component_error=error,passed=error<.0001))
    return dict(passed=bool(checks) and all(c["passed"] for c in checks),
                constructor_frames_only=True,tolerance=.0001,checks=checks)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("native",type=Path);p.add_argument("host",type=Path)
    p.add_argument("--ids",required=True)
    a=p.parse_args();result=check(a.native,a.host,a.ids.split(','))
    print(json.dumps(result,indent=2));raise SystemExit(0 if result["passed"] else 1)
