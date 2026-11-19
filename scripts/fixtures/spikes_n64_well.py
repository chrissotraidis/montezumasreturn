"""Normal T2 WELL key/return route, including a shelf jump before reentry."""
from fixtures.spikes_well import SpikesWell,verify
from fixtures.spikes_n64_ball import SpikesN64Ball
class SpikesN64Well(SpikesWell):
    swim_to=SpikesN64Ball.swim_to
    beach_ramp=SpikesN64Ball.beach_ramp
    def steer(self,target,seconds,**kwargs):
        if target==(86.18,41.3) and seconds==1.25:
            kwargs['jump']=True
        yield from super().steer(target,seconds,**kwargs)
control=SpikesN64Well().control
