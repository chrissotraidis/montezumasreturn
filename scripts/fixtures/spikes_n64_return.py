"""Portable ordinary T2 key collection, return and maze lock route."""
from fixtures.spikes_return import SpikesReturn, verify
from fixtures.spikes_n64_beach import SpikesN64Beach
from fixtures.spikes_n64_ball import SpikesN64Ball
class SpikesN64Return(SpikesReturn):
    press_top_button=SpikesN64Beach.press_top_button
    swim_to=SpikesN64Beach.swim_to
    beach_ramp=SpikesN64Ball.beach_ramp
    def play(self):
        yield from super().play()
        yield from self.aim(0)
        yield from self.hold(.2)
        self.checkpoint("facing the raised original maze door",("MZENTER",))
    def maze_unlocked(self):
        # Check the actual raised door. Inserted-key BODY_FADEAWAY is separate.
        return any(float(e['y'])>16.9 for e in self.frame.entities.get('SKIN',()) if e['y'])
control=SpikesN64Return().control
