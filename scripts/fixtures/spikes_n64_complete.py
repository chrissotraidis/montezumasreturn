"""Full ordinary T2 route, including surface controls and both rotating pads."""
from fixtures.spikes_n64_water_wheel import SpikesN64WaterRoute


class SpikesN64Complete(SpikesN64WaterRoute):
    pass


control=SpikesN64Complete().control
