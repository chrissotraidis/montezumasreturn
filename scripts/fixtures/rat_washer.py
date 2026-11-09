"""Ride the three original Rat Race washers to the sweep corridor.

Use rat_lift.py's entity IDs and set MONTE_ENTITY_ANONYMOUS_ROOM=WASHER.
"""

import json
import math

from fixtures.rat_lift import RatLift


class RatWasher(RatLift):
    def play(self):
        yield from super().play()
        yield from self.cross_washer()

    def platform(self, index, seconds=0):
        bx, by, bz = 127.300735 + 4.5 * index, 20.753832 + 2.5 * index, -12.88418
        for row in self.frame.entities.get("", ()):
            if row["home_room"] != "WASHER" or not row["x"]:
                continue
            x, y, z = (float(row[key]) for key in ("x", "y", "z"))
            dx, dz = x - bx, z - bz
            if abs(math.hypot(dx, dz) - 2) < .02 and abs(y - by - dx * .5) < .02:
                # Original WASHIT path: horizontal radius two, 1.25 rad/s;
                # height is synchronized with the east-west orbit position.
                theta = seconds * 1.25
                fx = dx * math.cos(theta) + dz * math.sin(theta)
                fz = dz * math.cos(theta) - dx * math.sin(theta)
                return bx + fx, by + .5 * fx, bz + fz
        raise ValueError(f"missing original WASHER platform {index + 1}")

    def jump_washer(self, index):
        self.phase = f"jumping to original washer platform {index + 1}"
        start = self.t
        while self.t < start + 1.25:
            x, _, z = self.platform(index, .16)
            keys = self.steer(x, z)
            if self.t < start + .60:
                keys.append("ctrl")
            yield keys
            x, y, z = self.platform(index)
            if (self.t > start + .64 and abs(self.f("player_y") - y - .607) < .14 and
                    math.hypot(self.f("player_x") - x, self.f("player_z") - z) < .98):
                self.checkpoint(f"mounted original washer platform {index + 1}", ("WASHER",))
                return
        self.checkpoint(f"missed original washer platform {index + 1}")
        raise ValueError("missed a rotating WASHER platform")

    def cross_washer(self):
        yield from self.point(120.62, -10.37, 2.9)
        yield from self.point(124.43, -10.36, 1.38)
        self.checkpoint("entered original WASHER", ("WASHER",))
        yield from self.jump((124.40, -10.43), (124.63, -10.13), (125.40, -9.43), .90)
        self.checkpoint("landed on original washer footstep", ("WASHER",))
        if self.f("player_y") < 19.7:
            raise ValueError("missed washer footstep")

        self.phase = "waiting for the first washer to approach the footstep"
        end = self.t + 6
        while self.t < end:
            x, y, z = self.platform(0, .70)
            if 125.3 < x < 126.1 and z > -12.04 and y < 20.14:
                break
            yield ()
        else:
            raise ValueError("could not time the first original washer platform")
        yield from self.jump_washer(0)

        for index in (1, 2):
            self.phase = f"waiting for original washer {index + 1} to approach"
            end = self.t + 6.5
            while self.t < end:
                x, y, z = self.platform(index, .66)
                if (math.hypot(x - self.f("player_x"), z - self.f("player_z")) < 1.90 and
                        .27 < y + .607 - self.f("player_y") < .82):
                    break
                yield ()
            else:
                raise ValueError("could not time an original washer transfer")
            yield from self.jump_washer(index)

        self.phase = "waiting for the final washer to reach the north ledge"
        yield from self.wait_for(lambda: self.f("player_x") > 137.20 and self.f("player_z") < -14.13 and
                                self.f("player_y") > 26.63, 6)
        self.checkpoint("on the final washer near the north ledge")
        end = self.t + 1.10
        while self.t < end:
            yield ["ctrl", *self.steer(138.37, -17.69)]
        yield from self.point(138.37, -19.53, 1.18)
        self.checkpoint("reached SWEEP from the original washer", ("SWEEP",))


def verify(output):
    end = json.loads((output / "report.json").read_text())
    if (end["level"] != "christ" or end["room"] != "SWEEP" or end["replay"] != "0" or
            end["level_mode"] != "0" or int(end["lives"]) != 3 or float(end["health"]) < .69):
        raise ValueError("did not cross the original washer room with three lives")


control = RatWasher().control
