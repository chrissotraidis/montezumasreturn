"""Native key-only audit: defeat the secret guard and collect its produced gem.

Use MONTE_ENTITY_AI_STATE=1 MONTE_ENTITY_ANONYMOUS_ROOM=SECROT,
--entity-ids 'PLAYER,EAGLEX*,WATGEO,JEFFRAT,SECGEO,GGEM',
--clock-step 8 --seconds 330 --close-on-stop. No injected state.
"""
import csv
import json
from fixtures.temple_jeffer import TempleJeffer
from fixtures.temple_to_rope import TempleToRope

class SecretGem(TempleJeffer):
    def play(self):
        yield from TempleToRope.play(self)
        yield from self.enter_jeffer()
        yield from self.collect_secret_gem()

    def collect_secret_gem(self):
        yield from self.steer((-30.0,-126.6),4.5)
        yield from self.steer((-25.0,-126.6),3.0)
        self.checkpoint('secret door approach')
        yield from self.steer((-20.0,-126.6),3.0)
        self.checkpoint('secret guard approach',('SECROT',))
        score=self.f('score')
        yield from self.fight('SECGEO',55)
        yield from self.hold(2)
        self.checkpoint('secret guard death and gem production')
        self.phase='following the produced gem'
        end=self.t+10
        while self.t<end and self.f('score')<score+2500:
            gems=[r for r in self.frame.entities.get('',()) if ((r['home_room']=='SECROT' and r.get('getter')=='004465b4') or r.get('kind')=='3')]
            if not gems:
                yield ()
                continue
            gem=gems[-1]
            yield from self.steer((float(gem['x']),float(gem['z'])),.15)
        if self.f('score')<score+2500:
            raise ValueError('produced gem was not collected')
        yield from self.hold(2)
        self.checkpoint('secret gem pickup approach')
        if self.f('score')<score+1500:
            raise ValueError('secret guard reward missing')

control=SecretGem().control


def verify(output):
    with (output/'entities.csv').open() as source:
        entities=list(csv.DictReader(source))
    dead=next((r for r in entities if r['id']=='SECGEO' and float(r['health'])<=0),None)
    if dead is None:
        raise ValueError('secret guard was not defeated')
    # The native movable getter distinguishes the new physical gem from
    # the pre-existing room light and pearl; it only reads its state.
    gem=next((r for r in entities if not r['id'] and r['home_room']=='SECROT' and
              r['getter']=='004465b4' and int(r['tick'])>int(dead['tick'])),None)
    if gem is None:
        raise ValueError('no new physical gem after the guard death')
    with (output/'campaign.csv').open() as source:
        rows=list(csv.DictReader(source))
    before=next(r for r in rows if r['tick']==dead['tick'])
    after=[r for r in rows if int(r['tick'])>int(dead['tick'])]
    death=next((r for r in after if int(r['score'])==int(before['score'])+1500),None)
    pickup=next((r for r in after if int(r['score'])==int(before['score'])+2500 and
                 int(r['treasure'])==int(before['treasure'])+1),None)
    if death is None or pickup is None or any(r['treasure_total']!=rows[0]['treasure_total'] for r in rows):
        raise ValueError('guard/gem rewards or unchanged total treasure did not match')
    result=dict(native_key_only=True,passed=True,death_tick=int(dead['tick']),
                gem_birth_tick=int(gem['tick']),pickup_tick=int(pickup['tick']),
                guard_points=1500,gem_points=1000,treasure_increment=1,
                treasure_total=int(rows[0]['treasure_total']),
                birth_pos=[float(gem[k]) for k in ('x','y','z')],
                birth_velocity=[float(gem[k]) for k in ('vx','vy','vz')])
    (output/'factory-observation.json').write_text(json.dumps(result,indent=2)+'\n')
