#!/usr/bin/env python3
"""Compare room/score/life order and explicitly selected enemy deaths.

This does not compare trajectories, timing, AI, rendering or whole-game parity.
"""
import argparse
import csv
import json
import math
from pathlib import Path


def campaign(path):
    rooms=[];scores=[];lives=[];previous=None;last_tick=-1;initial=None
    with path.open(newline='') as stream:
        for row in csv.DictReader(stream):
            tick=int(row['tick'])
            if tick<=last_tick:raise ValueError('campaign ticks must increase')
            last_tick=tick
            state={key:int(row[key]) for key in ('score','lives','state')}
            state['room']=row['room'].upper()
            if not state['room'] or state['score']<0 or state['lives']<0:
                raise ValueError('invalid campaign state')
            if initial is None:initial=state.copy()
            if previous is None or state['room']!=previous['room']:rooms.append(state['room'])
            if previous is not None:
                if state['score']!=previous['score']:scores.append([state['room'],state['score']])
                if state['lives']!=previous['lives']:lives.append([state['room'],previous['lives'],state['lives']])
            previous=state
    if previous is None:raise ValueError('empty campaign')
    return dict(initial=initial,rooms=rooms,scores=scores,lives=lives,finish=previous)


def deaths(path,actors):
    last={};result=[];previous_tick=-1;tick_names=set()
    with path.open(newline='') as stream:
        for row in csv.DictReader(stream):
            name=row['id'].upper()
            if name not in actors:continue
            tick=int(row['tick'])
            if tick<0 or tick<previous_tick:raise ValueError('unordered enemy observations')
            if tick!=previous_tick:tick_names=set();previous_tick=tick
            if name in tick_names:raise ValueError(f'ambiguous enemy observation: {tick}/{name}')
            tick_names.add(name)
            health=float(row['health'])
            if not math.isfinite(health):raise ValueError('nonfinite enemy health')
            if health<=0 and last.get(name,0)>0:result.append(name)
            last[name]=health
    return dict(kills=result,observed=sorted(last))


def check(reference_campaign,actual_campaign,reference_entities,actual_entities,actors):
    names=[name.strip().upper() for name in actors];actors=set(names)
    if not actors or '' in actors or len(names)!=len(actors):raise ValueError('select nonempty unique enemy names')
    reference=campaign(reference_campaign);actual=campaign(actual_campaign)
    reference.update(deaths(reference_entities,actors));actual.update(deaths(actual_entities,actors))
    checks={key:reference[key]==actual[key] for key in ('initial','rooms','scores','lives','kills')}
    checks['selected_actors']=reference['observed']==actual['observed']==sorted(actors)
    checks['complete']=reference['finish']==actual['finish'] and actual['finish']['state']==4
    return dict(passed=all(checks.values()),checks=checks,actors=sorted(actors),reference=reference,actual=actual,
                scope='event order and selected deaths; not trajectory, timing, AI, rendering or whole-game parity')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('reference_campaign','actual_campaign','reference_entities','actual_entities'):
        parser.add_argument(name,type=Path)
    parser.add_argument('--actors',required=True,help='comma-separated unique observed enemy names')
    args=parser.parse_args()
    result=check(args.reference_campaign,args.actual_campaign,args.reference_entities,args.actual_entities,args.actors.split(','))
    print(json.dumps(result,indent=2))
    return 0 if result['passed'] else 1


if __name__=='__main__':raise SystemExit(main())
