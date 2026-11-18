#!/usr/bin/env python3
"""Check private key-only guard replacement or produced-gem outcomes."""
import argparse
import csv
import json
from pathlib import Path


def check(campaign,entities,kind,target="GCGEORGE"):
    rows=list(csv.DictReader(campaign.open()))
    objects=list(csv.DictReader(entities.open()))
    stages={r["tick"]:float(r["stage_seconds"]) for r in rows}
    guard=[r for r in objects if r["id"]==(target if kind=="guard" else "SECGEO")]
    dead=next(r for r in guard if float(r["health"])<=0)
    result=dict(passed=False,key_only=True,kind=kind,death_tick=int(dead["tick"]))
    if kind=="guard":
        old=guard[0]["object"]
        born=next(r for r in guard if r["object"]!=old and float(r["health"])>0)
        delay=stages[born["tick"]]-stages[dead["tick"]]
        result.update(passed=abs(delay-1.7)<.05 and float(born["health"])==float(guard[0]["initial_health"]),
                      birth_tick=int(born["tick"]),restored_health=float(born["health"]),
                      death_to_birth_seconds=delay,birth_position=[float(born[k]) for k in ("x","y","z")])
    else:
        born=next(r for r in objects if r.get("kind")=="3")
        before=next(r for r in rows if r["tick"]==dead["tick"])
        after=[r for r in rows if int(r["tick"])>int(dead["tick"])]
        reward=next(r for r in after if int(r["score"])==int(before["score"])+1500)
        pickup=next(r for r in after if int(r["score"])==int(before["score"])+2500 and
                    int(r["treasure"])==int(before["treasure"])+1)
        result.update(passed=int(born["tick"])>=int(reward["tick"]) and int(pickup["tick"])>int(born["tick"]),
                      birth_tick=int(born["tick"]),reward_tick=int(reward["tick"]),pickup_tick=int(pickup["tick"]),
                      guard_points=1500,gem_points=1000,treasure_increment=1,
                      birth_position=[float(born[k]) for k in ("x","y","z")])
    return result

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("campaign",type=Path);parser.add_argument("entities",type=Path)
    parser.add_argument("--kind",choices=("guard","gem"),required=True)
    parser.add_argument("--target",default="GCGEORGE")
    args=parser.parse_args()
    report=check(args.campaign,args.entities,args.kind,args.target)
    print(json.dumps(report,indent=2));raise SystemExit(0 if report["passed"] else 1)
