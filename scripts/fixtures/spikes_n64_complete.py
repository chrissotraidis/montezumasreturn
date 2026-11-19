"""Full ordinary T2 route, including surface controls and both rotating pads."""
from fixtures.spikes_n64_appearance import SpikesN64AppearanceRoute


class SpikesN64Complete(SpikesN64AppearanceRoute):
    pass


control=SpikesN64Complete().control
