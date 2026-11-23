#!/usr/bin/env python3
"""Require every selected host health change in actual ROM entity telemetry.

Actor names must identify one actor per tick. Select enemies explicitly when
factory products reuse names. This checks portable determinism, not native AI
or damage fidelity.
"""
import argparse
import csv
import json
import math
from pathlib import Path


def compare(reference, actual, actors, tolerance=.000051):
    actors=set(actors)
    if not actors or not math.isfinite(tolerance) or tolerance<0:
        raise ValueError('need actor names and a finite nonnegative tolerance')
    observed={}
    with actual.open(newline='') as stream:
        for row in csv.DictReader(stream):
            if row['id'] not in actors:continue
            key=(int(row['tick']),row['id'])
            if key in observed:raise ValueError(f'ambiguous actual actor: {key}')
            observed[key]=float(row['health'])
    last={};required=[];found=set();mismatches=[];previous_tick=None;tick_names=set()
    with reference.open(newline='') as stream:
        for row in csv.DictReader(stream):
            name=row['id']
            if name not in actors:continue
            tick=int(row['tick']);key=(tick,name);health=float(row['health'])
            if not math.isfinite(health):raise ValueError(f'nonfinite reference health: {key}')
            if tick!=previous_tick:
                if previous_tick is not None and tick<previous_tick:raise ValueError('unordered reference ticks')
                previous_tick=tick;tick_names=set()
            if name in tick_names:raise ValueError(f'ambiguous reference actor: {key}')
            tick_names.add(name)
            if name not in last or health!=last[name]:required.append(key)
            last[name]=health
            if key in observed:
                found.add(key);value=observed[key]
                if not math.isfinite(value) or abs(value-health)>tolerance:
                    mismatches.append(dict(tick=tick,id=name,reference=health,
                                           actual=value if math.isfinite(value) else str(value)))
    missing=sorted(set(required)-observed.keys())
    unknown=sorted(observed.keys()-found)
    absent=sorted(actors-last.keys())
    return dict(passed=bool(observed) and not (missing or unknown or mismatches or absent),
                actors=sorted(actors),observations=len(observed),required_observations=len(required),
                required_initial=len(last),required_changes=len(required)-len(last),
                mismatches=mismatches,missing=missing,unknown=unknown,absent=absent,tolerance=tolerance)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('reference',type=Path)
    parser.add_argument('actual',type=Path)
    parser.add_argument('--actors',required=True,help='comma-separated unique actor names')
    parser.add_argument('--tolerance',type=float,default=.000051)
    args=parser.parse_args()
    result=compare(args.reference,args.actual,[name for name in args.actors.split(',') if name],args.tolerance)
    print(json.dumps(result,indent=2))
    return 0 if result['passed'] else 1


if __name__=='__main__':raise SystemExit(main())
