"""Normal T2 start through swimming, dry BEACH and the platform to BALL."""
import csv
import json
from fixtures.spikes_beach import SpikesBeach
from fixtures.spikes_boppers import SpikesBoppers
from fixtures.spikes_n64_beach import SpikesN64Beach
from fixtures.spikes_opening import verify_opening_trace

class SpikesN64Ball(SpikesBoppers):
    press_top_button=SpikesN64Beach.press_top_button
    swim_to=SpikesN64Beach.swim_to
    water_button=SpikesN64Beach.water_button
    def beach_ramp(self):
        self.phase="steer toward the dry BEACH"
        until=self.t+12
        while self.f("player_x")<44.08:
            if self.t>=until:
                raise ValueError("did not reach BEACH shallows")
            if self.row["locomotion"]=="2":
                yield from self.swim_to(44.5,9.8,-7.53,.026)
            else:
                yield from self.steer((44.5,-7.53),.026)
        yield from self.dry_beach_ramp()

    def play(self):
        yield from SpikesBeach.play(self)
        yield from self.beach_ramp()
        yield from self.board_platform()

control=SpikesN64Ball().control

def verify(output):
    end=json.loads((output/'report.json').read_text())
    if (end['level']!='t2' or end['room']!='BALL' or end['score']!='1500' or
            end['lives']!='3' or end['locomotion']!='1' or float(end['player_y'])<13.88):
        raise ValueError('did not cross the dry BEACH and platform into BALL')
    verify_opening_trace(output,int(end['tick']))
    rows=list(csv.DictReader((output/'campaign.csv').open()))
    if not any(r['room']=='BENDER' and r['locomotion']=='2' for r in rows):
        raise ValueError('missing submerged passage')
    if not any(r['room']=='BEACH' and r['locomotion']=='1' and float(r['player_x'])>47 for r in rows):
        raise ValueError('missing dry BEACH entry')
