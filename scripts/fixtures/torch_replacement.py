"""Native key-only audit: defeat a torchbearer and observe its replacement.

Use MONTE_ENTITY_AI_STATE=1, --entity-ids 'PLAYER,GCGEORGE*,GFACT*',
--clock-step 8 --seconds 85 --close-on-stop. This observes object identity;
it is not a portable-engine route and never injects state.
"""
import csv
import json
import math
import os
TARGET=os.environ.get("MR64_FACTORY_TARGET","GCGEORGE2")
first=None
born_at=None

def control(frame):
    global first,born_at
    r=frame.campaign
    if not r or not frame.entities.get('PLAYER'):
        return ()
    t=float(r['stage_seconds'])
    targets=frame.entities.get(TARGET,[])
    if first is None and targets:
        first=targets[0]['object']
    new=[x for x in targets if x['object']!=first and float(x.get('health') or 0)>0]
    if new:
        if born_at is None:
            born_at=t
            print('factory birth',frame.tick,t,new,flush=True)
        if t>born_at+.4:
            return None
        return ()
    if t>65:
        raise ValueError('no native torchbearer replacement before timeout')
    if r['room']!='NGCAVE' or t<9 or not targets:
        return ()
    target=next((x for x in targets if float(x.get('health') or 0)>0),None)
    if not target:
        return ()
    px,py,pz,yaw=(float(r[k]) for k in ('player_x','player_y','player_z','yaw'))
    dx,dz=float(target['x'])-px,float(target['z'])-pz
    distance=math.hypot(dx,dz)
    angle=math.remainder(math.atan2(dx,-dz)-yaw,math.tau)
    keys=[]
    if angle>.12: keys.append('right')
    if angle<-.12: keys.append('left')
    if abs(angle)<.35:
        if distance>1.05: keys.append('up')
        if distance<.65: keys.append('down')
        if float(target["y"])-py>.6 and distance<2.5: keys.append("ctrl")
        if distance<1.9 and t%.4<.12: keys.append('shift')
    return keys


def verify(output):
    with (output/'entities.csv').open() as source:
        groups={}
        for row in csv.DictReader(source):
            if row['id']==TARGET:
                groups.setdefault(row['object'],[]).append(row)
    if len(groups)!=2:
        raise ValueError('expected an initial guard and one new replacement identity')
    old,new=groups.values()
    dead=next((r for r in old if float(r['health'])<=0),None)
    if (dead is None or int(new[0]['tick'])<=int(old[-1]['tick']) or
            float(new[0]['health'])!=float(old[0]['initial_health'])):
        raise ValueError('replacement did not follow death/removal with restored health')
    with (output/'campaign.csv').open() as source:
        stages={r['tick']:float(r['stage_seconds']) for r in csv.DictReader(source)}
    result=dict(native_key_only=True,passed=True,death_tick=int(dead['tick']),
                birth_tick=int(new[0]['tick']),health=float(new[0]['health']),
                death_to_birth_seconds=stages[new[0]['tick']]-stages[dead['tick']])
    (output/'factory-observation.json').write_text(json.dumps(result,indent=2)+'\n')
