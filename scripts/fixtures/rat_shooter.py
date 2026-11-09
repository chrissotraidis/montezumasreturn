"""Ride the original Rat Race key lift and SHOOT return elevator."""

import csv
import json

from fixtures.rat_conch import RatConch


class RatShooter(RatConch):
    def play(self):
        yield from super().play()
        yield from self.shoot_return()
        yield from self.reach_bumpers()

    def shoot_return(self):
        self.phase = "riding the original flower-key lift"
        end = self.t + 6
        while self.t < end and self.f("player_y") < -24.82:
            yield self.steer(-12.05, 8.31)
        self.checkpoint("rode the original flower-key lift", ("KEY1",))
        if self.f("player_y") < -24.82:
            raise ValueError("the original flower-key lift did not carry the player")
        self.phase = "jumping east over the key guard bars after riding the lift"
        end = self.t + 1.45
        while self.t < end:
            yield ["ctrl", *self.steer(-8.67, 8.31)]
        self.checkpoint("left the flower-key lift over the east bars")
        for x, z, t in ((-8.62, 4.63, 1.35), (-11.61, 4.49, 1.14), (-11.61, .40, 1.62),
                        (-11.88, -.74, .70), (-13.01, -1.99, .94), (-14.81, -2.16, .95)):
            yield from self.point(x, z, t)
        self.checkpoint("entered the original SHOOT lift shaft", ("SHOOT",))
        yield from self.point(-17.45, -2.13, 1.18)
        self.phase = "riding the original SHOOT lift"
        end = self.t + 10
        while self.t < end and self.f("player_y") < .43:
            yield self.steer(-18.81, -2.13)
        self.checkpoint("reached the top of the original SHOOT lift", ("SHOOT",))
        if self.f("player_y") < .43:
            raise ValueError("the original SHOOT lift did not reach the upper floor")
        self.phase = "jumping west from the original SHOOT platform"
        end = self.t + 1.30
        while self.t < end:
            yield ["ctrl", *self.steer(-21.52, -2.16)]
        yield from self.hold(.12)
        self.checkpoint("left the original SHOOT lift onto the upper floor", ("SHOOT",))
        if self.f("player_y") < .35:
            raise ValueError("missed the original SHOOT lift landing")
        for x, z, t in ((-23.31, -2.91, .9), (-23.29, -5.67, 1.25), (-22.95, -6.79, .75),
                        (-21.72, -7.15, .79), (-15.2, -7.13, 2.1), (-12.75, -7.13, 1.05)):
            yield from self.point(x, z, t)
        self.checkpoint("entered original MRBUMP", ("MRBUMP",))

    def reach_bumpers(self):
        yield from self.point(-12.64, -5.18, .86)
        yield from self.point(-12.64, -1.10, 1.38)
        yield from self.jump((-12.63, -1.03), (-12.06, -1.03), (-10.83, -1.03), 1.02)
        self.checkpoint("landed on the original west MRBUMP shelf")
        if self.f("player_y") < 3.9:
            raise ValueError("missed original MRBUMP west shelf")
        yield from self.point(-10.44, -5.64, 1.58)


def verify(output):
    end = json.loads((output / "report.json").read_text())
    if (end["level"] != "christ" or end["room"] != "MRBUMP" or end["replay"] != "0" or
            end["level_mode"] != "0" or int(end["lives"]) != 3 or int(end["score"]) != 14100 or
            float(end["player_y"]) < 3.9):
        raise ValueError("did not return with the original flower key to the MRBUMP shelf")
    heights = []
    with (output / "entities.csv").open(newline="") as source:
        for row in csv.DictReader(source):
            if row["id"] == "SHOOTER" and row["room"] == "SHOOT" and row["y"]:
                heights.append(float(row["y"]))
    if not heights or min(heights) > -30 or max(heights) < -4.5:
        raise ValueError("the original SHOOT lift did not traverse its shaft")


control = RatShooter().control
