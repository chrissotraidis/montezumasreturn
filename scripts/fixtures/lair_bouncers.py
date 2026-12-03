"""Cross the original Lair rope and bouncers to CONNIE.

Use the lair_shaft.py telemetry settings, adding PENROPE to --entity-ids.
"""

import csv
import json

from fixtures.lair_shaft import LairShaft


class LairBouncers(LairShaft):
    def play(self):
        yield from super().play()
        yield from self.cross_spinning_bouncer()

    def west_release(self):
        return (self.f("player_x") < -59.62 and self.f("player_y") > 27.15 and
                self.player_velocity("x") < -1.2 and self.player_velocity("y") > 1.3)

    def leave_shaft(self):
        # The east jump catches the horizontal rope as it crosses PENDROPT.
        self.phase = "jumping east through the upper shaft portal"
        yield from self.wait_for(lambda: self.f("player_x") > -62.25, 2, "up")
        yield from self.hold(.89, "up", "ctrl")
        yield from self.exact(-59.48, 78.32, 1)
        self.checkpoint("caught the original rising horizontal rope", ("PENDROPT",))
        if self.row["locomotion"] != "5":
            raise ValueError("missed the original rising horizontal rope")
        yield from self.ride_pendulum_rope()
        self.phase = "waiting for the west swing toward the inclined bouncer"
        yield from self.wait_for(self.west_release, 6, "down")
        yield from self.hold(.095, "down", "ctrl")
        self.phase = "falling onto the original west bouncer"
        yield from self.wait_for(lambda: self.f("player_x") < -61.5 and
                                self.player_velocity("y") > 7, 3, "down")
        self.checkpoint("launched from the inclined west bouncer", ("PENDROPT",))
        self.phase = "carrying the launch to the upper east ledge"
        yield from self.wait_for(lambda: self.f("player_x") > -56.5, 3, "up")
        yield from self.exact(-54.65, 78.32, 2.4)
        self.checkpoint("landed on the upper east ledge", ("PENDROPT",))
        if self.f("player_y") < 29.9:
            raise ValueError("missed the original upper east ledge")
        yield from self.exact(-53.03, 78.32, 1.2)
        self.checkpoint("entered the spinning bouncer room", ("ROBOINGT",))

    def ride_pendulum_rope(self):
        yield from self.aim(1.57)
        self.phase = "riding the original horizontal rope upward"
        yield from self.wait_for(lambda: float(self.room_entity("PENROPE", "PENDROPT")["y"]) > 27.52, 6, "up")

    def spinning_bouncer_ready(self):
        return True

    def cross_spinning_bouncer(self):
        yield from self.exact(-51.38, 78.32, 1)
        if not self.spinning_bouncer_ready():
            yield from self.wait_for(self.spinning_bouncer_ready, 4)
        yield from self.hold(.73, "up", "ctrl")
        self.phase = "dropping onto the spinning bouncer"
        end = self.t + 2
        while self.t < end and self.player_velocity("y") < 7:
            dx = max(-3.1, min(3.1, (-48.92 - self.f("player_x")) * 6)) - self.player_velocity("x")
            dz = max(-2.1, min(2.1, (78.32 - self.f("player_z")) * 6)) - self.player_velocity("z")
            keys = []
            if abs(dx) > .26:
                keys.append("up" if dx > 0 else "down")
            if abs(dz) > .26:
                keys.append("x" if dz > 0 else "z")
            yield keys
        if self.player_velocity("y") < 7:
            raise ValueError("missed the original spinning bouncer")
        self.checkpoint("launched from the original spinning bouncer", ("ROBOINGT",))
        end = self.t + 5
        while self.t < end:
            x, y, z, _ = self.xyzh()
            if z > 91.8 and y < 33.5:
                break
            dx = max(-3.4, min(3.4, (-48.08 - x) * 6)) - self.player_velocity("x")
            dz = max(-3.6, min(3.6, (91.91 - z) * 6)) - self.player_velocity("z")
            keys = []
            if abs(dx) > .3:
                keys.append("up" if dx > 0 else "down")
            if abs(dz) > .3 and (dz > 0 or z > 88.8):
                keys.append("x" if dz > 0 else "z")
            yield keys
        self.checkpoint("reached the southern ledge", ("ROBOINGT",))
        if self.f("player_y") < 31:
            raise ValueError("missed the original spinning bouncer's southern ledge")
        yield from self.exact(-48.08, 94.14, 2.1)
        self.checkpoint("entered the lava stone room", ("CONNIE",))


def verify(output):
    row = json.loads((output / "report.json").read_text())
    if (row["room"] != "CONNIE" or row["replay"] != "0" or row["level_mode"] != "0" or
            int(row["lives"]) != 3 or int(row["score"]) != 11200 or float(row["health"]) < .7):
        raise ValueError("did not cross the original rope and bouncers with three lives")
    with (output / "campaign.csv").open(newline="") as source:
        if not any(row["room"] == "PENDROPT" and row["locomotion"] == "5" and
                   float(row["player_y"]) > 27 for row in csv.DictReader(source)):
            raise ValueError("did not ride the original raising rope")


control = LairBouncers().control
