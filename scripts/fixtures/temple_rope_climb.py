"""Climb the original vertical rope and dismount onto the high bridge pad."""

import math

from fixtures.temple_to_rope import TempleToRope


class TempleRopeClimb(TempleToRope):
    def play(self):
        yield from super().play()
        yield from self.climb_rope()
        yield from self.dismount_to_pad()

    def climb_rope(self):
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

    def dismount_to_pad(self):
        yield from self.hold(.45, "up")
        # While attached, the turn keys orbit the rope in the opposite
        # direction from the usual free movement. Face the pad before release.
        for _ in range(15):
            error = math.remainder(math.pi - self.f("yaw"), math.tau)
            if abs(error) < .025:
                break
            yield from self.seq((min(.30, max(.034, (abs(error) - .04) / 3.05)),
                                 "left" if error > 0 else "right"), (.16,))
        self.checkpoint("aligned rope dismount toward high south pad")
        yield from self.hold(.095, "ctrl")
        yield from self.hold(.83)
        self.checkpoint("dismounted onto high south pad")
        if self.f("player_y") < -35.4:
            raise ValueError("missed the high south pad")
        yield from self.aim(0)
        yield from self.steer_water(-55.55, -121.47, .75)
        self.checkpoint("aligned to jump to the first bridge")
        if self.f("player_y") < -35.4:
            raise ValueError("fell from the high south pad")


control = TempleRopeClimb().control
