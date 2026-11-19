#!/usr/bin/env python3
"""Check actual bumper states, pad launches, cue bindings and the ROM restore."""
import argparse
import json
import math
from pathlib import Path
import re
import struct
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'scripts'))
from fixtures.spikes_boppers import PADS


def rows(path):
    result={}
    for line in path.read_text().splitlines():
        if not line.startswith('MR64BP '):continue
        words=line.split();key=tuple(map(int,words[1:3]))
        if len(words)!=10 or key in result:raise ValueError('invalid bumper telemetry')
        result[key]=(int(words[3]),*map(float,words[4:]))
    return result


def check(assets,host,rom):
    expected,actual=rows(host),rows(rom);bad=[]
    for key in expected.keys()|actual.keys():
        a,b=expected.get(key),actual.get(key)
        if a is None or b is None or a[0]!=b[0] or any(not math.isfinite(y) or abs(x-y)>2e-6 for x,y in zip(a[1:],b[1:])):bad.append(key)
    manifest=json.loads((assets/'manifest.json').read_text());events=(assets/'events.bin').read_bytes()
    fx=json.loads((assets/'effects.json').read_text());data=(assets/'effects.bin').read_bytes()
    binding={event:cue for event,cue,kind,_ in fx['object_bindings'] if kind==4}
    def room(event):
        index=struct.unpack_from('>h',events,16+80*event+4)[0]
        return manifest['rooms'][index]['room']
    def sample(cue):
        index=struct.unpack_from('>H',data,24+16*len(fx['samples'])+28*cue)[0]
        return fx['samples'][index]['name']
    previous={};wanted=[];hits=[];pads=set();missing=[]
    for (tick,event),state in sorted(actual.items()):
        serial=state[0];delta=serial-previous.get(event,0);previous[event]=serial
        if delta<0 or delta>10:raise ValueError('unexpected bumper activation delta')
        if not delta:continue
        name=room(event);hits.append(dict(tick=tick,event=event,count=delta,room=name,position=list(state[1:4]),vy=state[5]))
        if name=='BOPPER' and state[5]>7.8 and state[2]<13.7:
            pads.update(x for x in PADS if abs(state[1]-x)<1)
        if event not in binding:missing.append(event)
        else:wanted.extend((tick-1,event,binding[event],sample(binding[event])) for _ in range(delta))
    cues=[];offset=0;restore=[]
    for line in rom.read_text().splitlines():
        marker=re.match(r'MR64 bumper snapshot tick=(\d+) bytes=(\d+) event=(\d+) serial=(-?\d+)',line)
        if marker:
            values=tuple(map(int,marker.groups()));restore.append(values);offset=values[0]-1
        cue=re.match(r'MR64 sfx tick=(\d+) reason=bumper owner=(\d+) cue=(\d+) sample=(\S+)',line)
        if cue:
            tick,event,ident=map(int,cue.groups()[:3]);cues.append((tick+offset,event,ident,cue[4]))
    rejected=re.search(r'MR64 effects played=\d+ stolen=\d+ rejected=(\d+)',rom.read_text())
    passed=bool(actual) and not bad and pads==set(PADS) and not missing and wanted==cues and len(restore)==1 and rejected is not None and int(rejected[1])==0
    return dict(passed=passed,host_rows=len(expected),rom_rows=len(actual),tolerance=2e-6,
                matched_pads=sorted(pads),activated_records=len(hits),activation_count=sum(h['count'] for h in hits),
                expected_cues=len(wanted),actual_cues=len(cues),cue_order_matches=wanted==cues,
                in_rom_restore=restore,missing_bindings=missing,first_mismatches=sorted(bad)[:5],hits=hits)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('assets','host','rom'):p.add_argument(name,type=Path)
    a=p.parse_args();report=check(a.assets,a.host,a.rom)
    print(json.dumps(report,indent=2));raise SystemExit(0 if report['passed'] else 1)
