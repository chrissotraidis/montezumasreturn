"""Carry the wind key back over the original CHURLZ cart and onto BLHL3."""

import csv
import json
import math

from fixtures.cat_caves_wind_key import CatCavesWindKey, verify as verify_wind


class CatCavesWindReturn(CatCavesWindKey):
    def play(self):
        yield from super().play()
        yield from self.leave_key_shelf()
        yield from self.cross_cart()
        yield from self.board_south_wind()

    def wind_platform(self, height):
        row = next((e for e in self.frame.entities.get("", ()) if e["home_room"] == "BLOWHALZ"
                    and e["y"] and abs(float(e["y"]) - height) < .025), None)
        if row is None:
            raise ValueError("BLOWHALZ platform missing from trace")
        return float(row["x"]), float(row["z"])

    def leave_key_shelf(self):
        yield from self.hold(.65)
        yield from self.point(87.48, 347.79, tol=.20)
        yield from self.aim(math.pi)
        yield from self.hold(.125, "up")
        start = self.t
        while self.t < start + 1.55 and not (self.row["locomotion"] == "4" and self.f("player_z") > 351.3):
            yield from self.air_point(87.47, 352.10, duration=.025,
                                      jump_hold=.04 if self.t < start + .16 else 0)
        if self.row["locomotion"] != "4" or self.f("player_z") < 351.3:
            raise ValueError("missed upper rope from the key shelf")
        self.checkpoint("regained upper rope from the key shelf")
        self.phase = "climb upper rope to the east exit"
        yield from self.wait_for(lambda: self.f("player_y") > 39.15, 7, "up")
        yield from self.aim_rope(math.pi)
        yield from self.hold(.095, "ctrl")
        yield from self.wait_for(lambda: self.row["locomotion"] != "4", .7)
        yield from self.air_point(87.52, 356.01, duration=1.12, jump_hold=0)
        yield from self.hold(.22)
        self.checkpoint("upper BUNCHALZ exit shelf")
        if self.f("player_y") < 37.1:
            raise ValueError("missed upper BUNCHALZ exit shelf")

    def cross_cart(self):
        yield from self.point(91.7, 356.34, tol=.23)
        self.checkpoint("entered CHURLZ", ("CHURLZ",))
        yield from self.point(102.70, 356.44, tol=.24)
        yield from self.aim(0)
        yield from self.point(102.73, 353.02, tol=.24)
        self.checkpoint("CHURLZ cart launch")
        yield from self.hold(2.8)
        self.checkpoint("after CHURLZ cart launch")
        yield from self.hold(.75, "up")
        self.checkpoint("first cart airborne second")
        yield from self.hold(.75, "up")
        self.checkpoint("second cart airborne second")
        yield from self.hold(.75, "up")
        self.checkpoint("third cart airborne second")
        yield from self.hold(.75, "up")
        self.checkpoint("fourth cart airborne second")

    def board_south_wind(self, *, dwell=3):
        yield from self.point(102.58, 310.27, tol=.23)
        yield from self.point(107.25, 310.23, tol=.23)
        yield from self.point(110.22, 310.29, tol=.23)
        self.checkpoint("entered FTHALLZ", ("FTHALLZ",))
        yield from self.point(113.02, 310.22, tol=.23)
        yield from self.point(113.04, 306.82, tol=.22)
        yield from self.point(113.11, 304.76, tol=.22)
        self.checkpoint("south BLOWHALZ shelf", ("BLOWHALZ",))
        yield from self.aim(0)
        self.phase = "wait for the low south wind platform"
        yield from self.wait_for(lambda: 112.2 < self.wind_platform(36.349)[0] < 114.45, 15)
        yield from self.air_point(113.05, 301.08, duration=1.13, jump_hold=.8)
        yield from self.hold(.2)
        self.checkpoint("first south wind platform")
        if not 37.05 < self.f("player_y") < 37.65:
            raise ValueError("missed the low south wind platform")
        yield from self.hold(dwell)
        self.checkpoint("riding the low south wind platform")

control = CatCavesWindReturn().control


def verify(output):
    """Require the original cart ride and safe boarding of the lowest wind platform."""
    verify_wind(output, end_room="BLOWHALZ", end_score="16300", end_treasure="13")
    end = json.loads((output / "report.json").read_text())
    if not (37.05 < float(end["player_y"]) < 37.65 and 300 < float(end["player_z"]) < 302):
        raise ValueError("did not land on the lowest wind platform")
    launched = landed = False
    with (output / "campaign.csv").open(newline="") as file:
        for row in csv.DictReader(file):
            if row["room"] != "CHURLZ":
                continue
            y, z = float(row["player_y"]), float(row["player_z"])
            launched |= 39 < y < 43 and 322 < z < 332
            landed |= launched and 36.6 < y < 38 and 310 < z < 314
    if not (launched and landed):
        raise ValueError("missing the original CHURLZ cart flight and landing")
