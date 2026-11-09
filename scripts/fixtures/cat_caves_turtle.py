"""Cross the stock Cat Caves turtle pool using only original keyboard input."""

import csv
import json
import math

from fixtures.cat_caves import CatCaves, verify as verify_key


class CatCavesTurtle(CatCaves):
    def air_point(self, x_goal, z_goal, duration=1.1, gain=4.2, jump_hold=.15, *, heading=None):
        # Releasing a movement key in the air does not stop Max. Use
        # opposite keys to brake before sliding off a moving shell.
        start = self.t
        while self.t < start + duration:
            x, _, z, h = self.xyzh()
            if heading is not None:
                h = heading
            p = self.frame.entities["PLAYER"][0]
            vx, vz = float(p["vx"]), float(p["vz"])
            want_x = max(-4.3, min(4.3, (x_goal-x)*gain))
            want_z = max(-4.3, min(4.3, (z_goal-z)*gain))
            ex, ez = want_x-vx, want_z-vz
            front, right = ex*math.sin(h)-ez*math.cos(h), ex*math.cos(h)+ez*math.sin(h)
            keys = ["ctrl"] if self.t < start + jump_hold else []
            if abs(front) > .21:
                keys.append("up" if front > 0 else "down")
            if abs(right) > .21:
                keys.append("x" if right > 0 else "z")
            yield keys

    def play(self):
        yield from super().play()
        yield from self.cross_turtle_pool()

    def cross_turtle_pool(self):
        yield from self.point(59.22, 270.63)
        yield from self.point(56.30, 270.65)
        self.checkpoint("entered Turtle", ("TURTLE",))
        yield from self.point(51.3, 273.62)
        yield from self.point(44.4, 274.51)
        yield from self.aim(math.pi)
        yield from self.point(43.3, 275.9, seconds=1.4)
        self.checkpoint("first turtle jump")
        yield from self.hop(43.3, 280.95, 27.4, "first shelf")
        yield from self.hold(2)
        self.checkpoint("established on shelf")
        yield from self.aim(3.12)
        self.phase = "wait for the first turtle near the shelf"
        yield from self.wait_for(lambda: self.t >= 141.80, 12)
        yield from self.air_point(43.22, 283.22, duration=1.10)
        yield from self.hold(.08)
        self.checkpoint("first turtle")
        if not 27.3 < self.f("player_y") < 28.1 or self.f("player_z") < 282:
            raise ValueError("missed the first turtle")
        self.phase = "ride the first turtle"
        yield from self.wait_for(lambda: self.t >= 157.02, 18)
        self.checkpoint("ready to jump to second turtle")
        yield from self.air_point(46.05, 291.19, duration=1.10)
        yield from self.hold(.11)
        self.checkpoint("second turtle")
        if not 27.45 < self.f("player_y") < 28.4:
            raise ValueError("missed the second turtle")
        yield from self.aim(2.90)
        self.phase = "second turtle approaching the third"
        yield from self.wait_for(lambda: self.t >= 173.00, 20)
        self.checkpoint("jump from second to third turtle")
        yield from self.air_point(45.00, 306.92, duration=1.12)
        yield from self.hold(.15)
        self.checkpoint("third turtle")
        if not 27.45 < self.f("player_y") < 28.4:
            raise ValueError("missed the third turtle")
        yield from self.aim(1.6)
        self.phase = "third turtle approaching the fourth"
        yield from self.wait_for(lambda: self.t >= 179.30, 12)
        self.checkpoint("jump from third to fourth turtle")
        yield from self.air_point(44.82, 312.17, duration=1.10)
        yield from self.hold(.16)
        self.checkpoint("fourth turtle")
        if not 27.45 < self.f("player_y") < 28.4:
            raise ValueError("missed the fourth turtle")
        yield from self.aim(3.0)
        self.phase = "fourth turtle approaching the final turtle"
        yield from self.wait_for(lambda: self.t >= 197.52, 22)
        # Step to the edge and keep the jump held for the long final gap.
        yield from self.air_point(39.8, 325.45, duration=.32, jump_hold=0)
        self.checkpoint("jump from fourth to final turtle")
        yield from self.air_point(41.65, 325.48, duration=1.25, jump_hold=.85)
        self.checkpoint("final turtle")
        if not self.f("player_y") > 27.15:
            raise ValueError("missed the final turtle")
        x, _, _, _ = self.xyzh()
        yield from self.air_point(x + 1.1, 329.2, duration=1.24, jump_hold=1.17)
        yield from self.hold(.24)
        self.checkpoint("far shore", ("TURTLE",))
        if self.f("player_y") < 29.30:
            raise ValueError("missed the far shore")


control = CatCavesTurtle().control


def verify(output):
    """Require both pearls, the original bounce, and dry ground beyond the pool."""
    verify_key(output, end_room="TURTLE", end_score="7600")
    end = json.loads((output / "report.json").read_text())
    if (end["treasure"] != "2" or float(end["player_y"]) < 29.30
            or float(end["player_z"]) < 328.4):
        raise ValueError("the route did not collect two pearls and reach the far shore")
    with (output / "campaign.csv").open(newline="") as file:
        bounce = next((row for row in csv.DictReader(file)
                       if row["room"] == "TURTLE"
                       and 324 < float(row["player_z"]) < 327.7
                       and float(row["player_y"]) > 29.5), None)
    if bounce is None:
        raise ValueError("missing the original final turtle bounce")
