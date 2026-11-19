"""Normal-start T2 WELL return and original rotating pads to HDKEE."""
from fixtures.spikes_boojump import SpikesBooJump,verify
from fixtures.spikes_n64_well import SpikesN64Well
class SpikesN64BooJump(SpikesBooJump,SpikesN64Well):
    pass
control=SpikesN64BooJump().control
