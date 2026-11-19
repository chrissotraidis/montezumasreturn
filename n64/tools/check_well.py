#!/usr/bin/env python3
"""Check actual CROSS/WELL traversal and the collected hidden-key inventory."""
import argparse
import csv
import json
import re
from pathlib import Path
from check_inventory import stock
from mr64events import fnv

def check(host,rom,campaign):
    expected,actual=stock(host),stock(rom)
    mismatch=[k for k in expected.keys()|actual.keys() if expected.get(k)!=actual.get(k)]
    key=fnv('HDKEY1');series=sorted((tick,value) for (tick,name),value in actual.items() if name==key)
    changes=[r for i,r in enumerate(series) if i==0 or series[i-1][1]!=r[1]]
    rows=list(csv.DictReader(campaign.open()));last=rows[-1]
    shaft=[r for r in rows if r['room'] in ('CROSS','WELL') and 85.8<float(r['player_x'])<86.6 and 40.8<float(r['player_z'])<41.7]
    min_y=min((float(r['player_y']) for r in shaft),default=0);max_y=max((float(r['player_y']) for r in shaft),default=-100)
    restore_ticks=[int(m[1]) for m in re.finditer(r'^MR64 snapshot restored tick=(\d+)',host.read_text(),re.M)]
    restores=len(restore_ticks)
    post_key_restores=sum(tick>=changes[-1][0] for tick in restore_ticks) if changes else 0
    route=('DUH','DIVER','CROSS','WELL','CROSS','DIVER','DUH');position=0
    for row in rows:
        if position<len(route) and row['room']==route[position]:position+=1
    route_complete=position==len(route)
    done='MR64 DONE ok well component ' in rom.read_text()
    passed=bool(actual) and not mismatch and [value for _,value in changes]==[0,1] and min_y<-7 and max_y>-6.2 and last['room']=='DUH' and int(last['score'])==5000 and restores==6 and post_key_restores>0 and route_complete and done
    return dict(passed=passed,inventory_rows=len(actual),exact_counts=not mismatch,hidden_key_transitions=changes,
                shaft_y_range=[min_y,max_y],host_restores=restores,post_key_restores=post_key_restores,route_complete=route_complete,first_mismatches=sorted(mismatch)[:5])
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('host','rom','campaign'):p.add_argument(name,type=Path)
    a=p.parse_args();report=check(a.host,a.rom,a.campaign)
    print(json.dumps(report,indent=2));raise SystemExit(0 if report['passed'] else 1)
