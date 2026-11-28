"""Exercise the six-room N64 probe through its first breathable surface."""

from fixtures.dragonfly_drain import DragonflyDrain


class DragonflyN64Drain(DragonflyDrain):
    # The source-backed friction pass reaches the first two of five chute pearls.
    opening_pearls = 2


control = DragonflyN64Drain().control
