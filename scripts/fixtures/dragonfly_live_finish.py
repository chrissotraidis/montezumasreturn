"""Complete normal Dragonfly with the interactive cartridge's 16 ms input clock."""
from fixtures.dragonfly_n64_finish import DragonflyN64Finish, ENTITY_NAMES


class DragonflyLiveFinish(DragonflyN64Finish):
    opening_pearls = 3
    swarm_gap = .85
    zing_alignment = .112

    def zing_disc(self):
        # Line up with the launcher before crossing to the rebound ledges.
        yield from self.hold(self.zing_alignment, "z")
        yield from super().zing_disc()


control = DragonflyLiveFinish().control
