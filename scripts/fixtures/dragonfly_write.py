"""Retrieve both Dragonfly Dungeon discs and return to the dry passage.

Set MONTE_ENTITY_ANONYMOUS_ROOM=ZING,WRITE and trace PLAYER,FBZOO,FZONE.
"""

import csv
import json
import math

from fixtures.dragonfly_zing import DragonflyZing


class DragonflyWrite(DragonflyZing):
    def play(self):
        yield from super().play()
        yield from self.leave_zing()
        yield from self.reach_write()
        yield from self.write_disc()
        yield from self.leave_write()

    def leave_zing(self):
        # Drop down the middle so the upper west ledge does not catch Max.
        yield from self.steer_water(.04, -11.24, 1.14)
        yield from self.hold(2.55)
        self.phase = "ZING return wall launcher"
        yield from self.wait_for(lambda: self.velocity("vx") < -18, 6, "x")
        self.phase = "rebounding toward ZING exit"
        yield from self.wait_for(lambda: self.f("player_y") > .52, 2)
        yield from self.wait_for(lambda: self.room == "DOME", 3, "z")
        self.checkpoint("returned to DOME with first disc")

    def reach_write(self):
        yield from self.steer_water(-12.16, -11.23, 1.55)
        yield from self.steer_water(-12.02, -7.21, 1.45)
        yield from self.steer_water(-11.83, -5.91, 1.07, True)
        self.checkpoint("landed on DOME bank")
        for x, z, seconds in (
            (-12.24, -4.8, .53), (-12.96, -3.84, .50),
            (-13.92, -3.12, .50), (-14.88, -2.16, .54),
            (-16.8, -2.16, .73), (-18.72, -2.4, .73),
            (-19.68, -3.12, .56), (-20.64, -4.08, .59),
            (-21.60, -5.04, .60), (-22.56, -6.0, .58),
        ):
            yield from self.steer_water(x, z, seconds)
        yield from self.steer_water(-23.75, -7.46, 1.1, True)
        self.checkpoint("landed on DOME high ramp")
        yield from self.steer_water(-24.68, -9.75, 1.14)
        yield from self.steer_water(-24.68, -14.35, 1.54)
        self.checkpoint("entered TOWRITE", ("TOWRITE",))
        for x, z, seconds in (
            (-25.68, -14.88, .54), (-26.64, -15.6, .51),
            (-27.60, -16.08, .50), (-28.56, -16.56, .50),
            (-29.52, -16.80, .53), (-30.48, -17.76, .65),
            (-31.39, -17.82, .59),
        ):
            yield from self.steer_water(x, z, seconds)
        self.checkpoint("entered WRITE", ("WRITE",))

    def write_disc(self):
        yield from self.steer_water(-34.28, -17.89, 1.24)
        yield from self.steer_water(-34.28, -14.20, 1.45)
        self.phase = "touching the WRITE underwater bubble switch"
        yield from self.swim_to(-36.36, -.245, -14.055, 16, .30, self.bubble_off)
        self.checkpoint("disabled the original WRITE bubble current")
        self.phase = "diving to the second original disc"
        yield from self.swim_to(-34.282, -16.148, -14.224, 15, .44)
        self.checkpoint("reached the second disc")

    def leave_write(self):
        yield from self.pitch_to(1.52, 2.65)
        self.phase = "returning to the WRITE surface"
        yield from self.wait_for(lambda: self.f("air") > .99 and self.f("player_y") > 5.15,
                                 10, "ctrl")
        self.checkpoint("surfaced in WRITE with both discs")
        yield from self.aim(0)
        yield from self.steer_water(-36.3, -14.4, 1.15, True)
        yield from self.steer_water(-35.85, -16.33, 1.28)
        yield from self.steer_water(-35.85, -17.7, 1.12, True)
        self.checkpoint("landed back on the WRITE bridge")
        yield from self.steer_water(-30.0, -17.81, 2.12)
        self.checkpoint("returned through TOWRITE", ("TOWRITE",))

    def bubble_off(self):
        rows = self.frame.entities.get("FBZOO", ())
        return bool(rows) and all(row["active"] == "0" for row in rows)

    def swim_to(self, tx, ty, tz, seconds, tolerance, finished=None):
        # The original underwater controls steer yaw and pitch. Apply
        # thrust only after the heading is close enough to the target.
        end = self.t + seconds
        while self.t < end:
            x, y, z, yaw = self.xyzh()
            if finished is not None:
                if finished():
                    return
            elif math.dist((x, y, z), (tx, ty, tz)) < tolerance:
                return
            vx, vy, vz = (self.velocity(key) for key in ("vx", "vy", "vz"))
            dx, dy, dz = tx - x - .28 * vx, ty - y - .28 * vy, tz - z - .28 * vz
            horizontal = math.hypot(dx, dz)
            pitch = math.atan2(dy, horizontal)
            turn = math.remainder(math.atan2(dx, -dz) - yaw, math.tau)
            tilt = pitch - self.f("pitch")
            keys = []
            if abs(turn) > .10 and horizontal > .18:
                keys.append("right" if turn > 0 else "left")
            if abs(tilt) > .10:
                keys.append("down" if tilt > 0 else "up")
            if abs(tilt) < .37 and (abs(turn) < .65 or abs(pitch) > 1.17):
                keys.append("ctrl")
            yield keys
        self.checkpoint("could not swim to target")
        raise ValueError("swim target not reached")


control = DragonflyWrite().control


def verify(output):
    end = json.loads((output / "report.json").read_text())
    if end["room"] != "TOWRITE" or end["lives"] != "3" or float(end["air"]) < .99:
        raise ValueError("expected to resurface and leave WRITE with all three lives")
    targets = {"ZING": (2.04, 27.218, -11.246), "WRITE": (-34.282, -16.148, -14.224)}
    last_disc, last_player, switches = {}, {}, set()
    with (output / "entities.csv").open(newline="") as file:
        for row in csv.DictReader(file):
            room = row["room"]
            if room not in targets or row["home_room"] != room:
                continue
            tick = int(row["tick"])
            if row["id"] == "FBZOO":
                switches.add(row["active"])
            elif row["id"] == "PLAYER":
                last_player[room] = tick
            elif not row["id"] and row["x"]:
                if math.dist(tuple(float(row[k]) for k in ("x", "y", "z")), targets[room]) < .04:
                    last_disc[room] = tick
    if switches != {"1", "0"}:
        raise ValueError("did not observe the original bubble switch deactivate")
    if any(room not in last_disc or last_disc[room] >= last_player.get(room, 0) for room in targets):
        raise ValueError("did not observe both original discs disappear")
