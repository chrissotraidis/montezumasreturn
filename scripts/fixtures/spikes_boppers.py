"""Ride the original BEACH platform and cross all four BOPPER pads."""

import csv
import json
import math

from fixtures.spikes_beach import SpikesBeach
from fixtures.spikes_opening import verify_opening_trace


class SpikesBoppers(SpikesBeach):
    def play(self):
        yield from super().play()
        yield from self.beach_ramp()
        yield from self.board_platform()
        yield from self.cross_boppers()

    def beach_ramp(self):
        self.phase = "swim toward the shallow beach"
        yield from self.aim(math.pi / 2)
        yield from self.wait_for(lambda: self.f("player_x") > 44.08, 6, "up", "ctrl")
        yield from self.dry_beach_ramp()

    def dry_beach_ramp(self):
        self.checkpoint("reached the shallows")
        yield from self.steer((47.22, -7.52), 1.72, jump=True)
        self.checkpoint("walked onto the dry BEACH")
        if self.row["locomotion"] != "1":
            raise ValueError("did not reach the dry beach")
        yield from self.steer((51.94, -7.50), 1.65)
        yield from self.steer((52.32, -1.23), 2.0)
        self.checkpoint("at the foot of the long BEACH ramp")
        yield from self.steer((39.05, -1.22), 4.6)
        self.checkpoint("upper BEACH deck")
        if self.f("player_y") < 13.30:
            raise ValueError("did not climb the beach ramp")
        yield from self.steer((38.69, -7.53), 2.1)
        yield from self.steer((51.14, -7.53), 4.2)
        self.checkpoint("upper BEACH departure ledge")

    def platform_z(self):
        return next(float(e["z"]) for e in self.frame.entities.get("", ())
                    if e["home_room"] == "BEACH" and e["x"]
                    and abs(float(e["x"]) - 54.8879) < .05)

    def board_platform(self):
        yield from self.steer((51.53, -7.53), .54)
        self.phase = "wait for the original BEACH platform"
        old_z = self.platform_z()
        end = self.t + 15
        while self.t < end:
            z = self.platform_z()
            if -8.96 < z < -8.76 and z > old_z:
                break
            old_z = z
            yield ()
        else:
            raise ValueError("missed original BEACH platform timing")
        self.checkpoint("jump toward BEACH platform")
        yield from self.hold(.11, "up")
        yield from self.steer(lambda: (54.887, self.platform_z()), 1.09, jump=True, maximum=4.2)
        yield from self.steer(lambda: (54.887, self.platform_z()), .49, maximum=3.2)
        self.checkpoint("landed on original BEACH platform")
        if not 14.30 < self.f("player_y") < 14.56 or abs(self.f("player_x") - 54.887) > 1:
            raise ValueError("missed the original BEACH platform")
        self.phase = "ride BEACH platform to the BALL corridor"
        yield from self.wait_for(lambda: self.platform_z() > -4.56, 7)
        yield from self.steer((57.48, -3.75), 1.13, jump=True)
        yield from self.hold(.18)
        self.checkpoint("landed on the BALL-side shelf")
        if self.f("player_y") < 13.88:
            raise ValueError("missed the BALL-side shelf")
        yield from self.steer((61.59, -3.72), 1.8)
        self.checkpoint("entered the original BALL corridor", ("BALL",))

    def cross_boppers(self):
        self.phase = "walk the original BALL corridor"
        yield from self.steer((62.07, -2.82), .85)
        yield from self.steer((62.09, 6.92), 3.60)
        self.checkpoint("entered the original BOPPER room", ("BOPPER",))
        yield from self.steer((62.10, 7.275), .65)
        self.checkpoint("aligned over the BOPPER ledge")
        for index, x in enumerate((65.17, 69.93, 74.56, 79.32), start=1):
            self.phase = f"BOPPER bounce {index}"
            deadline = self.t + 3
            start = self.t
            while self.t < deadline:
                p = self.frame.entities["PLAYER"][0]
                if abs(float(p["x"]) - x) < 1.0 and float(p["vy"]) > 7.8:
                    break
                if float(p["y"]) < 11.65:
                    raise ValueError(f"fell between the BOPPER platforms at {index}")
                yield from self.steer((x, 7.275), .026, jump=index == 1 and self.t < start + .7, maximum=4.25)
            else:
                raise ValueError(f"missed BOPPER bounce {index}")
            self.checkpoint(f"hit original BOPPER pad {index}")
        yield from self.steer((82.68, 7.276), 2.06)
        self.checkpoint("landed on the far BOPPER shelf")
        if self.f("player_y") < 13.4:
            raise ValueError("missed the far BOPPER shelf")
        yield from self.steer((84.19, 7.274), .85)
        self.checkpoint("entered original LILINK", ("LILINK",))

control = SpikesBoppers().control


def verify_boppers_trace(output, end_tick):
    verify_opening_trace(output, end_tick)
    pads = (65.17, 69.93, 74.56, 79.32)
    bounced = set()
    with (output / "entities.csv").open(newline="") as file:
        for row in csv.DictReader(file):
            if int(row["tick"]) > end_tick:
                break
            if row["room"] == "BOPPER" and row["id"] == "PLAYER" and row["vy"]:
                if 7.8 < float(row["vy"]) and float(row["y"]) < 13.7:
                    bounced.update(x for x in pads if abs(float(row["x"]) - x) < 1)
    if bounced != set(pads):
        raise ValueError("missing one or more original BOPPER pad bounces")


def verify(output):
    end = json.loads((output / "report.json").read_text())
    if (end["level"] != "t2" or end["room"] != "LILINK" or end["replay"] != "0"
            or end["lives"] != "3" or end["score"] != "1500"):
        raise ValueError("did not cross the original BOPPER room")
    verify_boppers_trace(output, int(end["tick"]))
