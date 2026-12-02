"""Follow the original Rat Race north fork through its three leaf platforms.

Use --guest-args='-wchrist.wpr christ', --clock-step 8 and the entity IDs
PLAYER,LEAF*. This is a direct start of the normal map.
"""

import csv
import json
import math

from fixtures.lair_boss import LairBoss
from fixtures.temple_waterway import Temple


class RatOpening(Temple):
    corridor_wait = 0.0
    steer = LairBoss.steer
    settle = LairBoss.settle
    start_lives = None

    def control(self, frame):
        if not frame.campaign or frame.campaign["level"] != "christ" or "PLAYER" not in frame.entities:
            return ()
        self.frame = frame
        if self.row["replay"] != "0" or self.row["level_mode"] != "0":
            raise ValueError("expected the original normal Rat Race map")
        if self.start_lives is None:
            self.start_lives = self.f("lives")
        if self.f("lives") < self.start_lives:
            self.checkpoint("lost a life in " + self.phase)
            raise ValueError("normal Rat Race rehearsal lost a life")
        return next(self.plan, None)

    def point(self, x, z, seconds):
        self.phase = f"moving to {(x, z)}"
        yield from self.settle(x, z, seconds)

    def jump(self, run, takeoff, land, duration=1.13):
        lx, lz = takeoff
        tx, tz = land
        span = math.dist(takeoff, land)
        dx, dz = (tx - lx) / span, (tz - lz) / span
        x, _, z, _ = self.xyzh()
        self.phase = "lining up original jump"
        yield from self.settle(*run, math.hypot(run[0] - x, run[1] - z) / 2.8 + .42)
        self.phase = f"approaching takeoff {(lx, lz)}"
        end = self.t + 1.1
        while self.t < end and (self.f("player_x") - lx) * dx + (self.f("player_z") - lz) * dz < -.05:
            yield self.steer(tx, tz)
        self.checkpoint("takeoff")
        self.phase = f"jumping to {land}"
        end = self.t + duration
        while self.t < end:
            yield ["ctrl", *self.steer(tx, tz)]
        yield from self.hold(.10)
        self.checkpoint("landed original jump")

    def play(self):
        yield from self.hold(3)
        self.checkpoint("normal Rat Race opening", ("WELCOME",))
        yield from self.point(62.2, -15.16, 2.35)
        # Jump past the guards before lining up the narrow east ramp.
        end = self.t + 1.07
        while self.t < end:
            yield ["ctrl", *self.steer(64.28, -15.16)]
        yield from self.hold(.10)
        yield from self.jump((64.85, -15.16), (65.94, -15.16), (70.25, -15.16))
        self.checkpoint("entered the original east corridor", ("THEREST",))
        yield from self.point(71.72, -15.13, 1.1)
        yield from self.point(73.91, -20.60, 1.95)
        # Moving blocks over the fork ramps and the VATOR lift start when
        # their rooms come into view, so the entrance camera (ad94519) shifted
        # their phase. Waiting here lines Max up with both: 1.12 s clears the
        # forks but misses the lift ascent, 1.20 s clears the stage, 1.28 s
        # misses the lift again.
        yield from self.hold(self.corridor_wait)
        yield from self.jump((74.03, -20.63), (74.80, -20.63), (78.25, -20.70))
        self.checkpoint("entered the fork room on its entry ramp", ("F",))
        if self.f("player_y") < -1.25:
            raise ValueError("missed the fork entry ramp")
        yield from self.jump((78.76, -20.69), (79.70, -20.69), (82.73, -20.69))
        yield from self.point(84.2, -20.70, .95)

        ramps = (
            ((87.26, -20.97), (88.17, -21.21), (91.59, -23.13), 1.13, 2.2),
            ((91.55, -23.25), (92.01, -23.80), (94.75, -26.30), 1.13, 3.2),
            ((94.92, -26.68), (95.16, -27.12), (97.94, -29.35), .98, 4.9),
        )
        for index, (run, takeoff, land, duration, height) in enumerate(ramps):
            yield from self.jump(run, takeoff, land, duration)
            if self.f("player_y") < height:
                raise ValueError("missed a fork ramp")
        yield from self.point(99.96, -30.53, 1.25)
        yield from self.point(99.96, -34.1, 1.45)
        self.checkpoint("reached the north fork", ("FLEFT",))
        yield from self.point(100.2, -35.68, .85)
        yield from self.point(101.65, -36.05, .9)
        yield from self.point(107.74, -36.05, 2.2)
        self.checkpoint("entered the original leaf platform room", ("DROPS",))

        yield from self.cross_leaves()
        yield from self.point(123.18, -32.53, 1.25)
        yield from self.jump((123.18, -32.53), (123.18, -32.10), (123.18, -30.48), .92)
        yield from self.point(120.88, -29.12, 1.35)
        yield from self.point(120.88, -26.7, 1.15)
        self.checkpoint("entered the original lift approach", ("TOVAT",))
        yield from self.point(120.88, -22.5, 1.45)
        self.checkpoint("entered the original lift room", ("VATOR",))

    def fork_piston(self):
        """Height of the moving block over the third fork ramp (room F)."""
        return next((float(e["y"]) for e in self.frame.entities.get("", ())
                     if e.get("home_room") == "F" and e["x"] and abs(float(e["x"]) - 95.01) < .05
                     and abs(float(e["z"]) + 26.21) < .05), None)

    def wait_for_fork_piston(self):
        # The block over the third ramp cycles every 98 ticks between y 3.42
        # and 6.42. From the second ramp's run-up Max reaches it
        # about 1.5 cycles later, so start at the bottom of a cycle to pass
        # under it near the top.
        if self.fork_piston() is None:
            return
        self.phase = "waiting for the fork piston"
        end = self.t + 2.2
        previous = self.fork_piston()
        while self.t < end:
            yield []
            now = self.fork_piston()
            if previous < 3.7 and now > previous:
                break
            previous = now

    def leaf(self, number):
        rows = [row for row in self.frame.entities.get(f"LEAF{number}", ())
                if row["home_room"] == "DROPS" and row["x"]]
        if len(rows) != 4:
            raise ValueError(f"missing the four original panels for leaf {number}")
        return tuple(sum(float(row[key]) for row in rows) / 4 for key in ("x", "y", "z"))

    def cross_leaves(self):
        yield from self.point(108.44, -35.85, .49)
        self.phase = "running to the original leaf takeoff lip"
        yield from self.wait_for(lambda: self.f("player_x") > 109.05, .7, "up")
        for number in range(3):
            self.phase = f"jumping to original leaf {number + 1}"
            start = self.t
            end = start + 1.2
            while self.t < end:
                x, _, z = self.leaf(number)
                keys = self.steer(x + .60 if number == 2 else x - .42, z)
                if self.t - start < .65:
                    keys.append("ctrl")
                yield keys
                vy = float(self.frame.entities["PLAYER"][0]["vy"])
                if (self.t - start > .55 and self.f("player_y") >= 5.72 + number and abs(vy) < .13 and
                        (number < 2 or self.f("player_x") > 118.05)):
                    break
            self.checkpoint(f"landed on leaf {number + 1}", ("DROPS",))
            if self.f("player_y") < 5.72 + number:
                raise ValueError(f"missed original leaf {number + 1}")

            # The four panels begin to fold shortly after the player lands.
            self.phase = "lining up at the leaf edge"
            end = self.t + (.43 if number == 2 else .38)
            edge = .40 if number == 2 else .23
            while self.t < end and self.f("player_x") < self.leaf(number)[0] + edge:
                x, _, z = self.leaf(number)
                target_z = self.leaf(number + 1)[2] if number < 2 else -35.65
                yield self.steer(x + .66, max(z - .35, min(z + .35, target_z)))
            self.checkpoint(f"taking off from leaf {number + 1}")

        self.phase = "jumping from the final leaf to the east walkway"
        end = self.t + .98
        while self.t < end:
            yield ["ctrl", *self.steer(122.55, -35.66)]
        yield from self.point(123.25, -35.65, .5)
        self.checkpoint("crossed all three leaves", ("DROPS",))
        if self.f("player_y") < 8.48:
            raise ValueError("missed the east walkway")


def verify(output):
    end = json.loads((output / "report.json").read_text())
    if (end["level"] != "christ" or end["room"] != "VATOR" or end["replay"] != "0" or
            end["level_mode"] != "0" or int(end["lives"]) != 3 or float(end["health"]) < .69):
        raise ValueError("did not reach the original Rat Race lift with three lives")
    with (output / "campaign.csv").open(newline="") as source:
        if not any(row["room"] == "DROPS" and 122.8 < float(row["player_x"]) < 123.5 and
                   float(row["player_y"]) > 8.5 for row in csv.DictReader(source)):
            raise ValueError("did not reach the high east ledge after the original three leaves")


control = RatOpening().control
