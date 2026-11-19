"""Full ordinary T2 route, including surface controls and both rotating pads."""
from fixtures.spikes_n64_conveyor import SpikesN64ConveyorRoute


class SpikesN64Complete(SpikesN64ConveyorRoute):
    pass


control=SpikesN64Complete().control
