"""Reach the WRITE bridge from the normal Dragonfly stage with controller input."""
from fixtures.dragonfly_write import DragonflyWrite
from fixtures.dragonfly_zing import DragonflyZing


class DragonflyWriteEntry(DragonflyWrite):
    opening_pearls = 2

    def play(self):
        yield from DragonflyZing.play(self)
        # Stay near the middle of the shaft to clear the west rebound ledge.
        yield from self.steer_water(.22, -11.23, 1.15)
        for _ in range(40):
            if self.f("player_y") < -7:
                break
            yield from self.steer_water(.20, -11.23, .15)
        yield from self.wait_for(lambda: self.velocity("vx") < -18, 6, "x")
        yield from self.wait_for(lambda: self.f("player_y") > .52, 2)
        yield from self.wait_for(lambda: self.room == "DOME", 3, "z")
        yield from self.reach_write()


control = DragonflyWriteEntry().control
