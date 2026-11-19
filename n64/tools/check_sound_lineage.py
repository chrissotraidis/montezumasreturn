#!/usr/bin/env python3
"""Check actual replacement births against sound/cue cache resets and loop restart."""
import argparse
import json
from pathlib import Path
import re
import struct


def check(assets,log):
    text=log.read_text();events=(assets/'events.bin').read_bytes();actors=(assets/'actors.bin').read_bytes()
    animation=(assets/'animations.bin').read_bytes();fx=(assets/'effects.bin').read_bytes()
    if events[:8]!=b'MR64EV03' or actors[:8] not in (b'MR64AC05',b'MR64AC06') or fx[:8]!=b'MR64FX02':raise ValueError('unsupported lineage metadata')
    n=struct.unpack_from('>H',events,8)[0];parents=[struct.unpack_from('>h',events,16+80*i+8)[0] for i in range(n)]
    instances=[struct.unpack_from('>h',events,16+80*i+10)[0] for i in range(n)]
    def below(event,root):
        while event>=0:
            if event==root:return True
            event=parents[event]
        return False
    samples,cues,player,objects,anims,factories=struct.unpack_from('>6H',fx,8)
    cue_base=24+16*samples;object_base=cue_base+28*cues+4*player
    bindings=[struct.unpack_from('>4H',fx,object_base+8*i) for i in range(objects)]
    clips,anim_count=struct.unpack_from('>HH',animation,8)
    anim_instances=[struct.unpack_from('>H',animation,16+20*clips+16*i)[0] for i in range(anim_count)]
    births={}
    for words in re.findall(r'^MR64L (.+)$',text,re.M):
        w=words.split();tick,slot,gen=map(int,w[:3]);template=bool(actors[16+124*slot+21]&8)
        if gen<(1 if template else 2):continue
        births.setdefault((slot,gen),tick)
    resets=re.findall(r'MR64 sfx lineage tick=(\d+) actor=(\d+) root=(\d+) generation=(\d+) voices=(\d+) objects=(\d+) cursors=(\d+)',text)
    rearmed={(int(tick),int(event)):(int(active),int(ready),int(loop)) for tick,event,active,ready,loop in
             re.findall(r'MR64 sfx rearm tick=(\d+) event=(\d+) active=(\d+) ready=(\d+) loop=(\d+)',text)}
    checks=[]
    for tick,slot,root,gen,voices,object_count,cursor_count in (map(int,row) for row in resets):
        expected_root=struct.unpack_from('>h',actors,16+124*slot+16)[0]
        expected_objects=sum(below(b[0],root) for b in bindings)
        expected_cursors=sum(below(instances.index(i),root) for i in anim_instances if i in instances)
        loops=[b[0] for b in bindings if b[2]==2 and below(b[0],root) and struct.unpack_from('>H',fx,cue_base+28*b[1]+2)[0]&4]
        restarted=[owner for owner in loops if re.search(fr'MR64 sfx tick={tick} reason=object owner={owner} ',text)]
        loop_states={owner:rearmed.get((tick,owner)) for owner in loops}
        valid_loops=all(row is not None and (row[1]==0 and row[2]==0 or row[1]==1 and row[2]==1 and owner in restarted)
                        for owner,row in loop_states.items())
        passed=(root==expected_root and births.get((slot,gen))==tick+1 and object_count==expected_objects and cursor_count==expected_cursors
                and valid_loops)
        checks.append(dict(actor=slot,generation=gen,tick=tick,old_voices_closed=voices,objects_reset=object_count,
                           cursors_reset=cursor_count,point_loops=loops,restarted_loops=restarted,rearmed_states=loop_states,passed=passed))
    covered={(x['actor'],x['generation']) for x in checks}
    return dict(passed=bool(checks) and covered==set(births) and all(x['passed'] for x in checks),births=len(births),resets=checks)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('assets',type=Path);p.add_argument('log',type=Path)
    a=p.parse_args();report=check(a.assets,a.log);print(json.dumps(report,indent=2));raise SystemExit(0 if report['passed'] else 1)
