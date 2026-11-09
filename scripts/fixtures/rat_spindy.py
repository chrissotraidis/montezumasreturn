"""Cross the original Rat Race SPINDY timed ramp and bumper puzzle."""

import csv
import json
import math

from fixtures.rat_socket import RatSocket


class RatSpindy(RatSocket):
    def play(self):
        yield from super().play()
        yield from self.spindy()

    def spindy(self):
        for x, z, t in ((47.61, 15.13, .63), (47.02, 16.22, .71), (46.18, 19.04, 1.1),
                        (44.64, 20.27, .80), (41.58, 20.28, 1.16), (39.55, 18.84, .98)):
            yield from self.point(x, z, t)
        self.checkpoint("entered the original timed ramp hall", ("SPINDY",))

        # The timer starts at the west floor button below the exit. Reach
        # it along the broad plinths, outside the center launch ramps.
        yield from self.point(38.78, 16.57, .95)
        for run, takeoff, land in ((38.68, 38.68, 36.20), (33.10, 33.09, 31.20),
                                   (28.09, 28.08, 26.12)):
            yield from self.jump((run, 16.60), (takeoff, 16.60), (land, 16.60), .85)
        yield from self.point(18.19, 16.66, 2.75)
        yield from self.point(17.95, 18.85, 1)
        start = self.t
        self.phase = "pressing the timed button"
        end = self.t + .86
        while self.t < end and not self.gate_moving():
            yield self.steer(16.70, 18.85)
        self.checkpoint("pressed the original SPINDY timer button")
        if not self.gate_moving():
            raise ValueError("the original SPINDY button did not move SCORE")

        yield from self.point(17.93, 20.79, .65)
        self.phase = "running east over the three plinths before the timer expires"
        limits = iter((23.48, 28.53, 33.56))
        limit = next(limits)
        jump_at = -1.0
        end = self.t + 8
        while self.t < end and self.f("player_x") < 35.97:
            if self.f("player_x") >= limit:
                jump_at = self.t
                limit = next(limits, math.inf)
            keys = self.steer(36.45, 20.78)
            if self.t < jump_at + .55:
                keys.append("ctrl")
            yield keys
        self.checkpoint("returned to the first original SPINDY ramp")
        yield from self.point(36.35, 18.83, .69)
        self.phase = "mounting the low end of the first original launch ramp"
        end = self.t + .64
        while self.t < end and self.f("player_y") < -2.47:
            yield self.steer(35.53, 18.82)
        self.checkpoint("mounted the first original SPINDY ramp")

        # Keep moving through each landing. Braking before the bumper
        # leaves the player under the original gate as it rises again.
        for takeoff, land, required in ((34.96, 30.83, -1.61), (29.93, 25.76, -.70),
                                        (24.89, 20.71, -.30)):
            self.phase = f"crossing the original launch gap to {land}"
            end = self.t + 1.30
            while self.t < end and self.f("player_x") > takeoff:
                yield self.steer(land, 18.82)
            self.checkpoint("took off from an original SPINDY ramp")
            started = self.t
            end = self.t + 1.35
            target_x = 15.28 if land < 22 else land - .67
            while self.t < end:
                keys = self.steer(target_x, 18.82)
                if self.t < started + .58:
                    keys.append("ctrl")
                yield keys
                if (self.t > started + .65 and self.f("player_x") < land + .49 and
                        self.f("player_y") > required):
                    vy = self.player_v("y")
                    if land < 22 and vy > 7 or land > 22 and abs(vy) < .32:
                        break
            self.checkpoint("landed after an original SPINDY ramp")
            if self.f("player_y") < required:
                raise ValueError("missed an original SPINDY launch ramp")
        self.checkpoint(f"reached SPINDY bumper {self.t - start:.2f}s after button approach")
        self.phase = "riding the original SPINDY bumper"
        end = self.t + 3.8
        while self.t < end:
            if self.f("player_y") > 4.93 and self.f("player_x") < 18.7:
                break
            yield self.steer(15.28, 18.82)
        yield from self.point(15.08, 18.81, 1.45)
        self.checkpoint("landed on the original SPINDY upper shelf")
        if self.f("player_y") < 4.5:
            raise ValueError("missed SPINDY upper shelf")
        yield from self.point(14.47, 16.93, 1.03)
        yield from self.point(14.45, 20.74, 1.38)
        yield from self.point(14.47, 18.83, .89)
        yield from self.point(9.91, 18.82, 1.65)
        self.checkpoint("left through the original SLIDE", ("SLIDE", "BUMHALL"))

    def gate_moving(self):
        return any(float(r["y"]) < 5.04 for r in self.frame.entities.get("SCORE", ()) if r["y"])


def verify(output):
    end = json.loads((output / "report.json").read_text())
    if (end["level"] != "christ" or end["room"] != "BUMHALL" or end["replay"] != "0" or
            end["level_mode"] != "0" or int(end["lives"]) != 3 or int(end["score"]) != 12100 or
            float(end["health"]) != 1):
        raise ValueError("did not pass the original timed hall and leave with full health")
    with (output / "campaign.csv").open(newline="") as source:
        if not any(row["level"] == "christ" and row["room"] == "SPINDY" and
                   float(row["player_x"]) < 16 and float(row["player_y"]) > 4.55
                   for row in csv.DictReader(source)):
            raise ValueError("did not land above the original timed gate")


control = RatSpindy().control
