#!/usr/bin/env python3
"""Read-only native audit of fixed-period ambient factory countdowns."""
import argparse
from collections import Counter,defaultdict
import csv
import json
from pathlib import Path
import struct


def read(path):
    with path.open() as source:return list(csv.DictReader(source))


def check(native,assets):
    rows=read(native/'entities.csv');campaign={int(x['tick']):x for x in read(native/'campaign.csv')}
    groups=defaultdict(list)
    for row in rows:
        if row.get('factory_period') and float(row['factory_period'])>1:groups[row['object']].append(row)
    manifest=json.loads((assets/'manifest.json').read_text());rooms=[x['room'] for x in manifest['rooms']]
    events=(assets/'events.bin').read_bytes();fx=(assets/'effects.bin').read_bytes()
    if fx[:8]!=b'MR64FX02':raise ValueError('requires integer-chance effects metadata')
    samples,cues,player,objects,anims,count=struct.unpack_from('>6H',fx,8)
    offset=24+16*samples+28*cues+4*player+8*objects+8*anims
    expected=Counter()
    for i in range(count):
        event,cue,period,chance,delay,life=struct.unpack_from('>HHfIff',fx,offset+20*i)
        room=rooms[struct.unpack_from('>h',events,16+80*event+4)[0]]
        expected[room,round(period,4),chance]+=1
    observed=Counter();updates=wraps=0;worst=0;bad=[]
    for address,sequence in groups.items():
        first=sequence[0];period=float(first['factory_period']);chance=float(first['factory_chance'])
        observed[first['home_room'],round(period,4),int(chance)]+=1
        for a,b in zip(sequence,sequence[1:]):
            if int(b['tick'])!=int(a['tick'])+1:continue
            old,new=float(a['factory_remaining']),float(b['factory_remaining'])
            if abs(new-old)<1e-8:continue
            dt=float(campaign[int(a['tick'])]['sim_dt']);want=old-dt;made=0
            while want<0:want+=period;made+=1
            error=abs(want-new);worst=max(worst,error);updates+=1;wraps+=made
            if error>.00005 or a['factory_on']!='1':bad.append((address,a['tick'],error))
    return dict(passed=bool(groups) and observed==expected and updates>100 and wraps>5 and not bad,
                native_read_only=True,native_rng_or_pcm_parity_claimed=False,factories=len(groups),
                matching_period_chance_multiset=observed==expected,changed_countdowns=updates,period_wraps=wraps,
                max_timer_error=worst,tolerance=.00005,first_mismatches=bad[:5])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('native',type=Path);p.add_argument('assets',type=Path)
    a=p.parse_args();report=check(a.native,a.assets);print(json.dumps(report,indent=2));raise SystemExit(0 if report['passed'] else 1)
