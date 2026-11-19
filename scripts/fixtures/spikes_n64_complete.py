"""Portable full T2 route, retaining the native path and robust vertical strokes."""
from fixtures.spikes_complete import SpikesComplete
from fixtures.spikes_n64_beach import SpikesN64Beach

class SpikesN64Complete(SpikesComplete):
    swim_to=SpikesN64Beach.swim_to

control=SpikesN64Complete().control
