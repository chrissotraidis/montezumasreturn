"""Bring the earned campaign profile through both Dragonfly lifts."""

import json
import math
import struct

from fixtures.dragonfly_lifts import DragonflyLifts


class DragonflyCampaign(DragonflyLifts):
    def reach_first_lift(self):
        # The dragonflies can catch Max just after the east disc is seated.
        # The original respawn keeps both sockets set.
        if self.room != "WENTER":
            yield from super().reach_first_lift()
            return
        self.phase = "waiting for the original pool respawn after both discs"
        yield from self.wait_for(lambda: self.room == "HICHAIR" and
                                 self.row["locomotion"] == "2"
                                 and 23 < self.f("player_z") < 34, 18)
        if not all(self.active(name) for name in ("DISCSL", "DISCSR")):
            raise ValueError("original disc sockets did not persist after respawn")
        self.checkpoint("original pool respawn with both sockets active")

    def enter_zing(self):
        yield from self.hold(.30)
        end = self.t + 3.1
        while self.t < end and self.f("player_x") < -14.89:
            yield from self.steer_water(-14.83, -6.5, .018)
        self.checkpoint("at the DOME shore lip")
        self.phase = "waiting for the rising water bob"
        end = self.t + 8
        while self.t < end:
            y = self.f("player_y")
            if y > -.284 and self.velocity("vy") > .035 and self.row["locomotion"] == "3":
                break
            yield from self.steer_water(-14.83, -6.49, .018)
        else:
            raise ValueError("did not catch the rising surface at the DOME lip")
        self.checkpoint("DOME shore takeoff")
        yield from self.wait_for(lambda: self.f("player_x") > -13.68, 1.36, "ctrl", "x", "up")
        self.checkpoint("climbed onto the original DOME shore")
        yield from self.steer_water(-10.1, -10.45, 1.35)
        yield from self.steer_water(-8.7, -11.23, 1.15)
        yield from self.steer_water(-6.6, -11.23, 1.1, True)
        self.checkpoint("passed the ZING doorway", ("ZING",))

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
        yield from self.steer_water(-22.91, -7.31, .95)
        self.checkpoint("at the original DOME upper step")
        yield from self.steer_water(-24.30, -7.65, 1.12, True)
        self.checkpoint("landed on DOME high ramp")
        if self.f("player_y") < 5.45:
            raise ValueError("did not reach the original DOME upper step")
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

    def write_disc_present(self):
        return any(r["home_room"] == "WRITE" and r["x"] and
                   math.dist(tuple(float(r[k]) for k in ("x", "y", "z")),
                             (-34.282, -16.148, -14.224)) < .07
                   for r in self.frame.entities.get("", ()))

    def write_disc(self):
        yield from self.steer_water(-34.28, -17.89, 1.24)
        yield from self.steer_water(-34.28, -14.20, 1.45)
        self.phase = "touching the WRITE underwater bubble switch"
        yield from self.swim_to(-36.36, -.245, -14.055, 16, .30, self.bubble_off)
        self.checkpoint("disabled the original WRITE bubble current")
        if not self.write_disc_present():
            raise ValueError("did not see the original second disc before descent")
        self.phase = "collecting the second original disc"
        yield from self.swim_to(-34.282, -16.148, -14.224, 19, .16,
                                lambda: not self.write_disc_present())
        self.checkpoint("collected the second original disc")

    def leave_write(self):
        yield from self.pitch_to(1.52, 2.65)
        self.phase = "returning to the WRITE surface"
        yield from self.wait_for(lambda: self.f("air") > .99 and self.f("player_y") > 5.15,
                                 11, "ctrl")
        self.checkpoint("surfaced in WRITE with both discs")
        yield from self.aim(0)
        yield from self.steer_water(-36.3, -14.4, 1.55, True)
        self.checkpoint("at the western original WRITE shelf")
        yield from self.steer_water(-35.85, -15.62, 1.33)
        self.checkpoint("settled on the original WRITE shelf")
        yield from self.steer_water(-35.85, -17.75, 1.28, True)
        self.checkpoint("landed back on the WRITE bridge")
        if self.f("player_y") < 7.07:
            yield from self.steer_water(-36.25, -15.55, .95)
            yield from self.hold(.18)
            yield from self.steer_water(-36.26, -17.8, 1.28, True)
            self.checkpoint("returned to the upper WRITE bridge")
        if self.f("player_y") < 7.07:
            raise ValueError("did not clear the upper WRITE lip")
        yield from self.steer_water(-30, -17.81, 2.26)
        self.checkpoint("returned through TOWRITE", ("TOWRITE",))


control = DragonflyCampaign().control


def verify(output):
    end = json.loads((output / "report.json").read_text())
    expected = {"level": "water", "room": "TSQUARE", "campaign_index": "3",
                "campaign_enabled": "1", "level_mode": "0", "replay": "0", "exit_flag": "0"}
    if any(end[key] != value for key, value in expected.items()):
        raise ValueError("expected the original campaign in TSQUARE without a replay or finish")
    before = (output / "before.plr").read_bytes()
    if len(before) != 2434 or struct.unpack_from("<I", before)[0] != 3:
        raise ValueError("expected a campaign profile with Dragonfly as the newest unlock")
