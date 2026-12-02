"""Carry the Rat Race flower key back to the lower SPIRAL room."""

import json
import math

from fixtures.rat_bumps import RatBumps


class RatSpiralReturn(RatBumps):
    def play(self):
        yield from super().play()
        yield from self.return_to_spiral()

    def return_to_spiral(self):
        for x, z, t in ((12.62, -3.02, 1.52), (13.54, -2.49, .74), (14.16, -1.57, .73),
                        (14.26, .55, .92), (14.22, 6.08, 1.84), (13.81, 7.61, .86),
                        (12.26, 8.32, .80), (10.84, 8.39, .75)):
            yield from self.point(x, z, t)
        self.checkpoint("returned to the upper CIRCK chamber", ("CIRCK",))
        yield from self.point(6.08, 8.38, 1.65)
        yield from self.jump((5.81, 8.39), (5.16, 8.39), (2.21, 8.16), 1.05)
        yield from self.point(2.00, 8.00, .62)
        yield from self.point(-.45, 9.45, 1.00)
        yield from self.point(-.45, 6.56, 1.02)
        self.checkpoint("picked up the original upper CIRCK melons")
        yield from self.point(1.68, 9.68, 1.25)
        yield from self.point(1.77, 13.36, 1.42)
        yield from self.point(3.98, 14.68, 1.08)
        yield from self.point(4.02, 16.69, .93)
        yield from self.jump((4.05, 14.98), (4.04, 15.34), (4.02, 16.78), .95)
        self.checkpoint("returned to original BUMHALL", ("BUMHALL",))
        for x, z, t in ((4.12, 17.31, .73), (5.35, 18.37, .90), (6.53, 18.78, .73)):
            yield from self.point(x, z, t)

        # Walk around to the east face. The original directional bumper
        # launches east only when struck from this side.
        yield from self.point(10.08, 18.83, 1.55)
        yield from self.point(9.72, 18.83, .42)
        self.phase = "approaching the original BUMHALL return bumper from the east"
        end = self.t + .72
        while self.t < end and self.f("player_x") > 9.30:
            yield self.steer(7.19, 18.86)
        self.checkpoint("takeoff for the original return bumper")
        end = self.t + 1.0
        while self.t < end and self.player_v("x") < 8:
            yield ["ctrl", *self.steer(7.19, 18.86)]
        if self.player_v("x") < 8:
            raise ValueError("missed the BUMHALL return bumper")
        self.checkpoint("triggered the original BUMHALL return bumper")
        yield from self.hold(.28)
        yield from self.point(14.16, 18.83, 1.55)
        self.checkpoint("rode the original bumper up SLIDE to SPINDY", ("SPINDY",))

        yield from self.point(16.22, 20.78, 1.12)
        self.phase = "returning east through the lower SPINDY hall"
        limits = iter((23.48, 28.53, 33.56))
        lip = next(limits)
        jump_at = -1
        end = self.t + 8.3
        while self.t < end and self.f("player_x") < 38.30:
            if self.f("player_x") >= lip:
                jump_at = self.t
                lip = next(limits, math.inf)
            keys = self.steer(38.61, 20.78)
            if self.t < jump_at + .55:
                keys.append("ctrl")
            yield keys
        yield from self.exit_spindy()

    def exit_spindy(self, approach_seconds=.90):
        yield from self.point(39.55, 20.25, approach_seconds)
        yield from self.jump((40.69, 20.28), (41.45, 20.28), (43.32, 20.28), 1.02)
        self.checkpoint("reentered original TOSPIND", ("TOSPIND",))
        for x, z, t in ((44.65, 20.27, .82), (46.18, 19.04, .90), (47.02, 16.22, 1.12),
                        (47.61, 15.13, .77), (51.74, 14.65, 1.45)):
            yield from self.point(x, z, t)
        self.checkpoint("returned to original SPIRAL with the flower key", ("SPIRAL",))


def verify(output):
    end = json.loads((output / "report.json").read_text())
    if (end["level"] != "christ" or end["room"] != "SPIRAL" or end["replay"] != "0" or
            end["level_mode"] != "0" or int(end["lives"]) != 3 or int(end["score"]) != 14700 or
            float(end["player_y"]) > -2.5):
        raise ValueError("did not return to the original SPIRAL floor with the flower key")


control = RatSpiralReturn().control
