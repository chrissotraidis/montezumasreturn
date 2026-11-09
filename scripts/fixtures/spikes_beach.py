"""Swim the original BENDER dogleg from WORKS into BEACH."""

import csv
import json
import math

from fixtures.spikes_opening import SpikesOpening, verify_opening_trace


class SpikesBeach(SpikesOpening):
    def play(self):
        yield from super().play()
        yield from self.reach_beach()

    def reach_beach(self):
        yield from self.hold(.46)
        yield from self.aim(math.pi)
        self.phase = "dive from the upper WORKS alcove"
        yield from self.wait_for(lambda: self.f("player_y") < 18.68, 5, "ctrl", "up")
        self.checkpoint("submerged below the upper alcove rim")
        yield from self.swim_until(29.36, 18.06, 2.22, 7,
                                   lambda: self.f("player_z") > 1.9)
        self.checkpoint("back in the main WORKS shaft")
        self.phase = "move above the clear side of the entrance ledge"
        yield from self.swim_until(26.56, 14.1, 3.74, 5,
                                   lambda: self.f("player_z") > 3.48)
        self.phase = "descend along the south wall below the entrance ledge"
        yield from self.swim_until(26.57, 1.55, 3.77, 10,
                                   lambda: self.f("player_y") < 1.8 and self.f("player_x") < 26.9)
        self.checkpoint("at the submerged WORKS exit")
        self.phase = "swim through the opened BENDER portal"
        yield from self.swim_until(26.51, 1.42, -3.36, 8,
                                   lambda: self.room == "BENDER")
        self.checkpoint("entered the original BENDER passage", ("BENDER",))
        self.phase = "follow the BENDER dogleg"
        yield from self.swim_until(27.17, 1.42, -7.53, 8,
                                   lambda: self.f("player_z") < -7.15)
        yield from self.swim_until(33.2, 1.54, -7.55, 8,
                                   lambda: self.f("player_x") > 32.83)
        self.checkpoint("under the BENDER ramp")
        self.phase = "rise through BENDER to BEACH"
        yield from self.swim_until(38.13, 7.99, -7.55, 12,
                                   lambda: self.room == "BEACH")
        self.checkpoint("crossed into BEACH", ("BEACH",))
        self.phase = "swim up to the BEACH surface"
        yield from self.swim_until(42.30, 10.05, -7.53, 8,
                                   lambda: self.f("air") > .98 and self.f("player_y") > 9.45)
        self.checkpoint("surfaced at BEACH")

    def swim_until(self, tx, ty, tz, seconds, finished):
        until = self.t + seconds
        while self.t < until and not finished():
            yield from self.swim_to(tx, ty, tz, .026)
        if not finished():
            self.checkpoint("swim target not reached: " + self.phase)
            raise ValueError("swim target not reached")

control = SpikesBeach().control


def verify(output):
    end = json.loads((output / "report.json").read_text())
    if (end["level"] != "t2" or end["room"] != "BEACH" or end["locomotion"] != "3"
            or end["score"] != "1500" or end["lives"] != "3" or end["replay"] != "0"
            or float(end["air"]) < .98):
        raise ValueError("did not surface in the original BEACH with all three lives")
    end_tick = int(end["tick"])
    verify_opening_trace(output, end_tick)
    with (output / "campaign.csv").open(newline="") as file:
        if not any(row["room"] == "BENDER" and int(row["tick"]) < end_tick
                   and row["locomotion"] == "2" for row in csv.DictReader(file)):
            raise ValueError("missing the original submerged BENDER crossing")
