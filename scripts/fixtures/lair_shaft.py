"""Climb the original seven-platform shaft beyond the Lair bridge.

Add FHITT to MONTE_ENTITY_ANONYMOUS_ROOM and use lair_bridge.py's entity IDs.
"""

import csv
import json
import math

from fixtures.lair_bridge import LairBridge


class LairShaft(LairBridge):
    def play(self):
        yield from super().play()
        yield from self.climb_shaft()
        yield from self.leave_shaft()

    def leave_shaft(self):
        yield from self.wait_for(lambda: self.room == "PENDROPT", 2, "ctrl")
        self.checkpoint("reached the upper rope room", ("PENDROPT",))

    def climb_shaft(self):
        yield from self.exact(-43.44, 76.80, 3.9)
        yield from self.exact(-50.85, 76.92, 2.7)
        yield from self.exact(-50.85, 79.52, 1.2)
        self.checkpoint("collected the original melons past the bridge", ("RETHALLT",))
        yield from self.exact(-54.45, 78.31, 1.55)
        self.checkpoint("entered the moving platform shaft", ("FHITT",))
        yield from self.exact(-59.45, 78.32, 1.9)
        self.phase = "waiting for a lower platform near the entrance ramp"
        yield from self.wait_for(lambda: 77.7 < self.platform(1)[2] < 79.1, 8)
        yield from self.hold(.24, "down")
        yield from self.hold(.77, "down", "ctrl")
        yield from self.exact(-62.9, 78.32, .6)
        first = 2 if self.f("player_y") > 3.2 else 1
        self.checkpoint(f"mounted original shaft platform {first}", ("FHITT",))
        for current in range(first, 7):
            if current in (2, 5):
                yield from self.board_vertical_lift(current, current + 1)
            else:
                yield from self.jump_to_platform(current, current + 1)

    def platform(self, number):
        # FHITT's authored platforms share the same X position. The
        # vertical lifts share Z and occupy separate height ranges.
        y, z = ((1.734, None), (2.554, None), (7.359, 79.588), (12.241, None),
                (13.036, None), (15.918, 79.588), (18.703, None))[number - 1]
        candidates = []
        for entity in self.frame.entities.get("", ()):
            if entity["home_room"] != "FHITT" or not entity["x"]:
                continue
            x, ty, tz = (float(entity[key]) for key in ("x", "y", "z"))
            if abs(x + 63.0645) > .03:
                continue
            if ((z is None and abs(ty - y) < .045) or
                    (z is not None and abs(tz - z) < .04 and
                     abs(ty - y) < (4.05 if number == 3 else 2.05))):
                candidates.append((x, ty, tz))
        if len(candidates) != 1:
            raise ValueError(f"expected original FHITT platform {number}; include FHITT in anonymous rooms")
        return candidates[0]

    def shaft_steering(self, goal_z, speed_x, speed_z, gain_z, threshold_z, threshold_x=.29):
        px, _, pz, _ = self.xyzh()
        dx = max(-speed_x, min(speed_x, (-63.06 - px) * 6)) - self.player_velocity("x")
        dz = max(-speed_z, min(speed_z, (goal_z - pz) * gain_z)) - self.player_velocity("z")
        keys = []
        if abs(dx) > threshold_x:
            keys.append("up" if dx > 0 else "down")
        if abs(dz) > threshold_z:
            keys.append("x" if dz > 0 else "z")
        return keys

    def board_vertical_lift(self, source, target):
        # Remain just outside the descending lift. Jump first, then move
        # into its narrow footprint as it reaches the bottom of its path.
        minimum = 3.359 if target == 3 else 13.918
        offset = 1.91 if source == 2 else 1.82
        self.phase = f"waiting at the north edge of platform {source}"
        end = self.t + 10
        previous = self.platform(target)[1]
        while self.t < end:
            y = self.platform(target)[1]
            goal_z = self.platform(source)[2] - offset
            z = self.f("player_z")
            if (minimum + .14 < y < minimum + .40 and y < previous and
                    abs(z - goal_z) < .28 and z > 80.91 and abs(self.player_velocity("z")) < 3):
                break
            previous = y
            yield self.shaft_steering(goal_z, 2.1, 2.6, 6, .42)
        else:
            raise ValueError(f"could not line up for original lift {target}")
        yield from self.hold(.225, "ctrl")
        end = self.t + .70
        while self.t < end:
            yield ["ctrl", *self.shaft_steering(79.59, 2.6, 3.7, 7, .29)]
        yield from self.hold(.15)
        self.confirm_landing(target)

    def jump_to_platform(self, source, target):
        # These slabs follow a one-radian-per-second sine path in Z.
        centre = (78.802, 81.690, 79.588, 77.981, 81.695, 79.588, 77.305)[target - 1]
        half_width = (2.899, 2.174, .725, 2.899, 2.899, .725, 2.174)[target - 1]
        margin = half_width - .52
        previous_t, previous = self.t, self.platform(target)[2]
        end = self.t + 12
        self.phase = f"timing shaft platform {source} to {target}"
        while self.t < end:
            yield ()
            _, y, z = self.platform(target)
            dt = self.t - previous_t
            if dt <= 0:
                continue
            velocity = (z - previous) / dt
            previous_t, previous = self.t, z
            lead = .63
            forecast = centre + (z - centre) * math.cos(lead) + velocity * math.sin(lead)
            _, py, pz, _ = self.xyzh()
            if (py - .88 > self.platform(source)[1] - .25 and .16 < y + .89 - py < .97 and
                    max(0, abs(pz - forecast) - margin) < 1.91):
                goal_z = max(forecast - margin, min(forecast + margin, pz))
                break
        else:
            raise ValueError(f"no transfer to original shaft platform {target}")
        start = self.t
        while self.t < start + .99:
            _, py, pz, _ = self.xyzh()
            _, y, z = self.platform(target)
            if self.t > start + .62 and abs(py - (y + .89)) < .085 and abs(pz - z) < half_width - .2:
                break
            yield ["ctrl", *self.shaft_steering(goal_z, 3.7, 3.7, 7, .30, .31)]
        yield from self.hold(.11)
        self.confirm_landing(target)

    def confirm_landing(self, number):
        if abs(self.f("player_y") - (self.platform(number)[1] + .89)) > .32:
            raise ValueError(f"missed original shaft platform {number}")
        self.checkpoint(f"landed on original shaft platform {number}", ("FHITT",))


def verify(output):
    row = json.loads((output / "report.json").read_text())
    if (row["room"] != "PENDROPT" or row["replay"] != "0" or row["level_mode"] != "0" or
            int(row["lives"]) != 3 or int(row["score"]) != 9200 or float(row["health"]) < .7):
        raise ValueError("did not climb the original shaft with all three lives")
    with (output / "campaign.csv").open(newline="") as source:
        if not any(row["room"] == "FHITT" and float(row["player_y"]) > 19.5
                   for row in csv.DictReader(source)):
            raise ValueError("missing the original upper platform landing")


control = LairShaft().control
