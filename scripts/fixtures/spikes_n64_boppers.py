"""Normal T2 start through swimming, BEACH and all four BOPPER pads."""
from fixtures.spikes_boppers import SpikesBoppers, verify
from fixtures.spikes_n64_ball import SpikesN64Ball

class SpikesN64Boppers(SpikesBoppers):
    swim_to=SpikesN64Ball.swim_to
    beach_ramp=SpikesN64Ball.beach_ramp

control=SpikesN64Boppers().control
