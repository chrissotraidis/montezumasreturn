#!/usr/bin/env python3
"""Compare production C with bounded original evaluator and scalar observations."""
import argparse
import csv
import json
import math
from pathlib import Path
import subprocess


def check(native,probe):
    with (native/'axis-radial.csv').open() as f:rows=list(csv.DictReader(f))
    records=[];expected=[]
    for row in rows:
        if [float(row[k]) for k in ('ax','ay','az')]!=[0,1,0] or row['effect']!='1':
            raise ValueError('expected observed vertical acceleration profile')
        frame=[float(row[f'frame{k}']) for k in range(12)]
        if frame!=[1,0,0,0,1,0,0,0,1,0,0,0]:
            raise ValueError('unexpected evaluator frame')
        keys=('mass','x','y','z','cx','cy','cz','magnitude','falloff')
        records.append(' '.join(row[k] for k in keys))
        expected.append([float(row[k]) for k in ('fx','fy','fz')])
        if any(float(row[k])!=0 for k in ('ix','iy','iz')):
            raise ValueError('unexpected impulse from acceleration profile')
    result=subprocess.run([str(probe)],input='\n'.join(records)+'\n',text=True,capture_output=True,check=True)
    actual=[[float(v) for v in line.split()] for line in result.stdout.splitlines()]
    errors=[math.dist(a,e) for a,e in zip(actual,expected) if len(a)==3]
    zero=sum(all(v==0 for v in e) for e in expected)
    with (native/'axis-scale-oracle.csv').open() as f:scalars=list(csv.DictReader(f))
    records=[' '.join(row[k] for k in ('radius2','magnitude','falloff')) for row in scalars]
    result=subprocess.run([str(probe),'scale'],input='\n'.join(records)+'\n',text=True,capture_output=True,check=True)
    observed=[float(v) for v in result.stdout.splitlines()]
    scalar_errors=[abs(a-float(r['scale'])) for a,r in zip(observed,scalars)]
    finite=all(math.isfinite(v) for v in errors+scalar_errors)
    passed=(len(rows)>=300 and 10<=zero<len(rows)-10 and len(actual)==len(errors)==len(rows)
            and len(scalars)==len(observed)==36 and finite and max(errors)<=.0005 and max(scalar_errors)<=.00002)
    return dict(passed=passed,native_evaluator_samples=len(rows),zero_force_samples=zero,
                active_force_samples=len(rows)-zero,max_force_error=max(errors,default=None),
                force_tolerance=.0005,native_scalar_cases=len(scalars),
                max_scalar_error=max(scalar_errors,default=None),scalar_tolerance=.00002)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('native',type=Path);parser.add_argument('probe',type=Path)
    args=parser.parse_args();report=check(args.native,args.probe)
    print(json.dumps(report,indent=2));return 0 if report['passed'] else 1

if __name__=='__main__':raise SystemExit(main())
