"""Reach and climb the original vertical rope using only native key input."""

from fixtures.temple_to_rope import TempleToRope


class TempleRopeClimb(TempleToRope):
    def play(self):
        yield from super().play()
        # The rope only catches an inward trajectory. Start outside the
        # cylinder, jump above the lower end, then move into the rope.
        yield from self.steer_water(-55.710, -122.38, 4.0)
        yield from self.hold(.31, "ctrl")
        self.phase = "moving inward above the lower rope endpoint"
        yield from self.wait_for(lambda: self.row["locomotion"] == "4", 2, "up")
        self.checkpoint("grabbed the vertical rope")
        self.phase = "climbing the vertical rope"
        yield from self.wait_for(lambda: self.f("player_y") > -32.23, 7, "up")
        if self.row["locomotion"] != "4":
            raise ValueError("the original player detached before reaching the top")
        self.checkpoint("reached the top of the original vertical rope")


control = TempleRopeClimb().control
