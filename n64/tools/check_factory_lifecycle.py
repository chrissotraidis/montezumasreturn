#!/usr/bin/env python3
"""Compare actual host/ROM lifecycle rows, without comparing native AI paths."""
import argparse
import json
import math
from pathlib import Path


def rows(path):
    result={}
    for line in path.read_text().splitlines():
        if not line.startswith("MR64L "): continue
        words=line.split()[1:]
        if len(words) not in (16,19): raise ValueError("invalid lifecycle telemetry")
        key=tuple(map(int,words[:2]))
        if key in result: raise ValueError("duplicate lifecycle row")
        result[key]=tuple(map(int,words[2:6]))+tuple(map(float,words[6:]))
    return result


def check(host,rom):
    expected,actual=rows(host),rows(rom)
    mismatch=[]
    for key in expected.keys() | actual.keys():
        a,b=expected.get(key),actual.get(key)
        if a is None or b is None or len(a)!=len(b) or a[:4]!=b[:4] or any(not math.isfinite(y) or abs(x-y)>.000002 for x,y in zip(a[4:],b[4:])):
            mismatch.append(key)
    births={slot for (_,slot),r in actual.items() if r[0]>1}
    return dict(passed=bool(expected) and not mismatch,host_rows=len(expected),rom_rows=len(actual),
                tolerance=.000002,reused_lineage_slots=sorted(births),first_mismatches=sorted(mismatch)[:5])

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("host",type=Path);parser.add_argument("rom",type=Path)
    args=parser.parse_args()
    report=check(args.host,args.rom)
    print(json.dumps(report,indent=2));raise SystemExit(0 if report["passed"] else 1)
