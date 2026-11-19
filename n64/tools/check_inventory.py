#!/usr/bin/env python3
"""Compare actual inventory state, key consumption and the ROM restore."""
import argparse
import csv
import json
from pathlib import Path
import re
import struct
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from mr64events import fnv


def stock(path):
    result={}
    for line in path.read_text().splitlines():
        if not line.startswith('MR64I '):continue
        _,tick,name,count=line.split();key=int(tick),int(name,16)
        if key in result or not 0<=int(count)<=0xffffffff:raise ValueError('invalid inventory telemetry')
        result[key]=int(count)
    return result


def check(assets,host,rom,entities):
    expected,actual=stock(host),stock(rom)
    bad=sorted(k for k in expected.keys()|actual.keys() if expected.get(k)!=actual.get(k))
    inventory=(assets/'inventory.bin').read_bytes();items,pickups,gates,_=struct.unpack_from('>4H',inventory,8)
    names=struct.unpack_from('>'+str(items)+'I',inventory,16);key=fnv('SKEY');item=names.index(key)
    gate_records=list(struct.iter_unpack('>4H',inventory[16+4*items+4*pickups:]))
    key_gates=[event for event,ident,quantity,consume in gate_records if ident==item and quantity==1 and consume==1]
    if len(key_gates)!=1:raise ValueError('expected one authored SKEY-consuming lock')
    series=sorted((tick,count) for (tick,name),count in actual.items() if name==key)
    transitions=[(tick,count) for i,(tick,count) in enumerate(series) if i==0 or series[i-1][1]!=count]
    entered=set();rom_door=[]
    restores=[]
    for line in rom.read_text().splitlines():
        if line.startswith('MR64J '):
            words=line.split()
            if int(words[2],16)==fnv('SKIN'):rom_door.append(float(words[5]))
        if line.startswith('MR64G '):
            _,tick,event,inside=line.split()
            if int(event)==key_gates[0] and int(inside):entered.add(int(tick))
        match=re.fullmatch(r'MR64 inventory snapshot tick=(\d+) bytes=(\d+)',line)
        if match:restores.append(tuple(map(int,match.groups())))
    ordered=len(transitions)==3 and [count for _,count in transitions]==[0,1,0]
    consumed_in_zone=ordered and transitions[-1][0] in entered
    restored_key=ordered and len(restores)==1 and transitions[1][0]<=restores[0][0]<transitions[2][0]
    door=[r for r in csv.DictReader(entities.open()) if r['id']=='SKIN']
    door_rise=float(door[-1]['y'])-float(door[0]['y']) if door else 0
    host_restores=sum(l.startswith('MR64 snapshot restored') for l in host.read_text().splitlines())
    done='MR64 DONE ok inventory component ' in rom.read_text()
    passed=bool(actual) and not bad and ordered and consumed_in_zone and restored_key and door_rise>2.3 and host_restores==6 and done and bool(rom_door) and max(rom_door)>16.9
    return dict(passed=passed,host_rows=len(expected),rom_rows=len(actual),exact_counts=not bad,
                item_names=items,pickup_bindings=pickups,conditions=gates,key_transitions=transitions,
                consuming_gate=key_gates[0],consumed_in_zone=consumed_in_zone,in_rom_restore=restores,
                restored_key=restored_key,host_restores=host_restores,host_door_rise=door_rise,
                rom_door_max_y=max(rom_door,default=None),door_scope='actual ROM lock-target transforms; framebuffer inspected separately',first_mismatches=bad[:5])
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('assets','host','rom','entities'):p.add_argument(name,type=Path)
    a=p.parse_args();report=check(a.assets,a.host,a.rom,a.entities)
    print(json.dumps(report,indent=2));raise SystemExit(0 if report['passed'] else 1)
