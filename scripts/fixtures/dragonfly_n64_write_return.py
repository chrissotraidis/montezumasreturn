"""Continue the two-disc WATER route across the bridge to TOWRITE."""
from fixtures.dragonfly_n64_two_discs import DragonflyTwoDiscs


class DragonflyWriteReturn(DragonflyTwoDiscs):
    def play(self):
        yield from super().play()
        yield from self.aim(0)
        # Make enough horizontal room to reach the west ledge after takeoff.
        yield from self.steer_water(-33.44, -14.25, 1.45)
        yield from self.hold(.2)
        yield from self.steer_water(-36.3, -14.4, 1.15, True)
        yield from self.steer_water(-35.85, -16.33, 1.28)
        yield from self.steer_water(-35.64, -17.82, 1.0, True)
        yield from self.steer_water(-30.0, -17.81, 2.12)
        self.checkpoint("returned through TOWRITE with both discs", ("TOWRITE",))


control = DragonflyWriteReturn().control
