#!/usr/bin/env python3
"""Audit short native air-controller death motion against passive integration.

Compare successive native velocities after health reaches zero, before any
collision; this does not compare the portable AI's earlier trajectories.
"""
import argparse
import csv
import json
import math
from pathlib import Path
import struct


def check(native,assets):
    actors=(assets/"actors.bin").read_bytes()
    if actors[:8] not in (b"MR64AC04",b"MR64AC05",b"MR64AC06"):raise ValueError("requires lifecycle actor definitions")
    definitions={}
    for i in range(struct.unpack_from(">H",actors,8)[0]):
        at=16+124*i
        if actors[at+20]!=1:continue
        name=actors[at:at+16].split(b"\0")[0].decode()
        definitions[name]=(struct.unpack_from(">f",actors,at+48)[0],struct.unpack_from(">f",actors,at+112)[0])
    campaign={r["tick"]:r for r in csv.DictReader((native/"campaign.csv").open())}
    groups={name:[] for name in definitions}
    for r in csv.DictReader((native/"entities.csv").open()):
        if r["id"] in groups and float(r["health"])<=0:groups[r["id"]].append(r)
    errors=[];gravity_errors=[]
    for name,rows in groups.items():
        mass,air=definitions[name]
        for previous,current in zip(rows[:5],rows[1:6]):
            if int(current["tick"])!=int(previous["tick"])+1:raise ValueError("missing native frame")
            step=float(campaign[current["tick"]]["sim_dt"])/10
            predicted=[float(previous[k]) for k in ("vx","vy","vz")]
            gravity=predicted[:]
            for _ in range(10):
                for velocity,fall in ((predicted,False),(gravity,True)):
                    speed=math.sqrt(sum(v*v for v in velocity))
                    ratio=max(0,1-7.04*air/mass*speed*step)
                    for k in range(3):velocity[k]*=ratio
                    if fall:velocity[1]-=10*step
            actual=[float(current[k]) for k in ("vx","vy","vz")]
            errors.append(max(abs(a-b) for a,b in zip(actual,predicted)))
            gravity_errors.append(max(abs(a-b) for a,b in zip(actual,gravity)))
    return dict(passed=len(errors)==10 and max(errors)<.0001,transitions=len(errors),
                max_velocity_error=max(errors),gravity_model_max_error=max(gravity_errors),
                tolerance=.0001,native_air_death_only=True)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("native",type=Path);p.add_argument("assets",type=Path)
    a=p.parse_args();report=check(a.native,a.assets)
    print(json.dumps(report,indent=2));raise SystemExit(0 if report["passed"] else 1)
