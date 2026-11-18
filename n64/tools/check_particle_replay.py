#!/usr/bin/env python3
"""Compare actual portable feather state, clocks and lifetime counters."""
import argparse
import json
import math
from pathlib import Path


def rows(path):
    result={}
    for line in path.read_text().splitlines():
        words=line.split()
        if not words or words[0] not in ("MR64P","MR64Q","MR64R"):continue
        kind=words.pop(0)
        key=(kind,int(words[0]),int(words[1]) if kind!="MR64Q" else -1)
        if key in result:raise ValueError("duplicate particle telemetry")
        integers={"MR64P":4,"MR64Q":6,"MR64R":2}[kind]
        values=tuple(int(x) for x in words[:integers])+tuple(float(x) for x in words[integers:])
        if kind=="MR64R":values=(*values[:3],int(words[3]),int(words[4]))
        result[key]=values
    return result


def check(host,rom):
    a,b=rows(host),rows(rom); mismatch=[];worst=0
    for key in a.keys()|b.keys():
        x,y=a.get(key),b.get(key)
        if x is None or y is None or len(x)!=len(y):mismatch.append(key);continue
        bad=False
        for v,w in zip(x,y):
            if isinstance(v,int):bad|=v!=w
            else:
                error=abs(v-w);worst=max(worst,error)
                bad|=not math.isfinite(w) or error>2e-6
        if bad:mismatch.append(key)
    counts=[v for k,v in sorted(b.items()) if k[0]=="MR64Q"]
    final=counts[-1] if counts else None
    emitters={k[2]:v[-1] for k,v in sorted(b.items()) if k[0]=="MR64R"}
    passed=bool(counts) and not mismatch and final[1]==0 and final[2]>=8 and final[2]==final[3] and not final[5] and all(x>0 for x in emitters.values())
    return dict(passed=passed,host_rows=len(a),rom_rows=len(b),tolerance=.000002,max_error=worst,
                births=final[2] if final else 0,expired=final[3] if final else 0,peak=final[4] if final else 0,
                emitter_births=emitters,first_mismatches=sorted(mismatch)[:5])

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("host",type=Path);p.add_argument("rom",type=Path)
    args=p.parse_args();report=check(args.host,args.rom);print(json.dumps(report,indent=2));raise SystemExit(0 if report["passed"] else 1)
