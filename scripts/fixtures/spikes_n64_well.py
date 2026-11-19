"""Normal T2 WELL key/return route, including a shelf jump before reentry."""
from fixtures.spikes_well import SpikesWell,verify
from fixtures.spikes_n64_ball import SpikesN64Ball
class SpikesN64Well(SpikesWell):
    press_top_button=SpikesN64Ball.press_top_button
    swim_to=SpikesN64Ball.swim_to
    water_button=SpikesN64Ball.water_button
    beach_ramp=SpikesN64Ball.beach_ramp
    def wait_south_wedges(self):
        def height():
            return next(float(e["y"]) for e in self.frame.entities.get("", ())
                        if e["home_room"] == "SKALLEY2" and e["x"] and e["y"]
                        and abs(float(e["x"]) - 81.397316) < .02)
        self.phase = "wait for the south spike crossing phase"
        prior = height()
        until = self.t + 12
        while self.t < until:
            current = height()
            if 7.35 < current < 7.5 and current < prior:
                return
            prior = current
            yield ()
        raise ValueError("south spikes did not reach the crossing phase")
    def steer(self,target,seconds,**kwargs):
        if target==(86.18,41.3) and seconds==1.25:
            kwargs['jump']=True
        yield from super().steer(target,seconds,**kwargs)
control=SpikesN64Well().control
