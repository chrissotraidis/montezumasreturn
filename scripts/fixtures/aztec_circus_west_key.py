"""Collect the original west key in normal Aztec Circus.

Use aztec_circus_west_passage.py's settings, add LAVA to the anonymous
room list, and trace LAGLEN and GCAGE. The route uses the original lava
checkpoint once and finishes with one life.
"""

import math

from fixtures.aztec_circus_west_passage import AztecCircusWestPassage


class AztecCircusWestKey(AztecCircusWestPassage):
    def cage_y(self):
        return self.entity_xyz("GCAGE")[1]

    def key_on_cage(self):
        x, y, z = self.entity_xyz("GCAGE")
        return any(row["home_room"] == "LAVA" and row["active"] == "1" and row["x"] and
                   abs(float(row["x"]) - x) < .02 and abs(float(row["y"]) - y - 3) < .02 and
                   abs(float(row["z"]) - z) < .02
                   for row in self.frame.entities.get("", ()))

    def cross_lava_gap_from_east(self):
        yield from self.drive(.30, 122.11, .42, jump=True)
        yield from self.drive(.31, 122.11, .95)

    def lower_cage(self):
        self.phase = "driving the original cage guard toward the lava"
        if not self.key_on_cage():
            raise ValueError("include LAVA in MONTE_ENTITY_ANONYMOUS_ROOM to trace the original key")
        yield from self.drive(-28.48, 122.15, 1.58)
        yield from self.drive(-25.38, 124.02, 1.44)
        yield from self.aim(0)
        yield from self.wait_for(lambda: self.entity_xyz("LAGLEN")[0] > -28.3, 6)
        yield from self.drive(-23.45, 123.83, .68)
        yield from self.drive(-23.53, 122.35, .75)

        for attempt in range(2):
            deadline = self.t + 24
            attacks = 0
            jump_end = kick_start = kick_end = ready = 0
            lives = int(self.row["lives"])
            while self.t < deadline:
                gx, _, gz = self.entity_xyz("LAGLEN")
                if self.cage_y() < .59:
                    self.checkpoint("Glen fell into the lava and the original cage lowered")
                    return
                if int(self.row["lives"]) < lives:
                    break
                x, _, z, yaw = self.xyzh()
                dx, dz = gx - x, gz - z
                distance = math.hypot(dx, dz)
                angle = math.remainder(math.atan2(dx, -dz) - yaw, math.tau)
                keys = self.steering(gx, max(120.48, min(123.86, gz + .82)), maximum=4.4)
                if abs(angle) > .25:
                    keys.append("right" if angle > 0 else "left")
                if distance < 1.82 and abs(angle) < .67 and self.t >= ready:
                    attacks += 1
                    jump_end = self.t + .19
                    kick_start = self.t + .085
                    kick_end = self.t + .23
                    ready = self.t + .53
                if self.t < jump_end:
                    keys.append("ctrl")
                if kick_start <= self.t < kick_end:
                    keys.append("space" if attacks % 3 else "shift")
                yield keys
            if self.cage_y() < .59:
                self.checkpoint("Glen fell into the lava and the original cage lowered")
                return
            if int(self.row["lives"]) < lives and attempt == 0:
                yield from self.hold(.50)
                yield from self.drive(4.04, 122.10, .78)
                yield from self.cross_lava_gap_from_east()
                self.checkpoint("returned from the original lava checkpoint", ("LAVA",))
        raise ValueError("the original cage did not lower")

    def collect_west_key(self):
        self.phase = "taking the original key from the lowered cage"
        if not self.key_on_cage():
            raise ValueError("the original key was missing before collection")
        for x, z, seconds in ((-11.50, 122.12, 4.0), (-23.80, 122.12, 3.75),
                              (-28.66, 123.67, 1.7), (-33.22, 123.67, 1.5),
                              (-38.51, 123.70, 1.75), (-40.04, 122.12, .95)):
            if self.f("player_x") > x + .2:
                yield from self.drive(x, z, seconds)
        yield from self.drive(-41.90, 122.12, .40, jump=True)
        yield from self.drive(-41.90, 122.12, .80)
        if self.key_on_cage():
            raise ValueError("did not collect the original west key")
        self.checkpoint("collected the original west key", ("LAVA",))

    def play(self):
        yield from super().play()
        yield from self.lower_cage()
        yield from self.collect_west_key()


control = AztecCircusWestKey().control
