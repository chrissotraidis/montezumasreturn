"""Reach the separate wind-gate key through the original pipe and ropes."""

import csv
import json
import math

from fixtures.cat_caves_second_key import CatCavesSecondKey, verify as verify_second
from fixtures.dragonfly_drain import DragonflyDrain


class CatCavesWindKey(CatCavesSecondKey):
    def play(self):
        yield from super().play()
        yield from self.swim_pipe()
        yield from self.wind_key()

    def aim_rope(self, target):
        for _ in range(15):
            error = math.remainder(target - self.f("yaw"), math.tau)
            if abs(error) < .025:
                break
            yield from self.seq((min(.30, max(.034, (abs(error)-.04)/3.05)),
                                 "left" if error > 0 else "right"), (.16,))

    def enter_pipe_hatch(self):
        yield from self.point(55.37, 348.18, tol=.25)

    def swim_pipe(self):
        yield from self.enter_pipe_hatch()
        self.phase = "drop through opened CPPUSHZ hatch"
        yield from self.wait_for(lambda: self.room == "CPPIPEZ", 5)
        self.checkpoint("entered CPPIPEZ")
        self.phase = "enter water below CPPUSHZ"
        yield from self.wait_for(lambda: self.row["locomotion"] in ("2", "3"), 4)
        self.checkpoint("splashed into CPPIPEZ")
        yield from self.aim(math.pi / 2)
        yield from DragonflyDrain.pitch_to(self, -.52, 1.3)
        self.phase = "dive below east pipe ceiling"
        yield from self.wait_for(lambda: self.f("player_y") < 14.3, 5, "ctrl")
        self.checkpoint("aligned beneath flooded pipe")
        yield from DragonflyDrain.pitch_to(self, 0, 1.3)
        yield from self.cross_flooded_pipe()
        self.checkpoint("at rising east pipe")
        yield from DragonflyDrain.pitch_to(self, .41, 1.3)
        self.phase = "swim up the east pipe"
        yield from self.wait_for(lambda: self.row["locomotion"] != "2" or self.room == "BUNCHALZ",
                                 12, "ctrl")
        self.checkpoint("surfaced at east pipe")
        self.phase = "reach BUNCHALZ from the water"
        yield from self.wait_for(lambda: self.room == "BUNCHALZ", 11, "ctrl", "up")
        self.checkpoint("reached BUNCHALZ", ("BUNCHALZ",))

    def cross_flooded_pipe(self):
        self.phase = "swim through CPPIPEZ"
        yield from self.wait_for(lambda: self.f("player_x") > 71.3, 15, "ctrl")

    def wind_key(self):
        # Routes that collect the mid-shaft coins arrive here already on the rope.
        if self.row["locomotion"] != "4":
            yield from self.point(85.77, 349.36, tol=.22)
            yield from self.point(86.78, 347.72, tol=.19)
            yield from self.aim(math.pi / 2)
            self.checkpoint("lined up the lower rope")
            yield from self.hold(.31, "ctrl")
            self.phase = "grab lower BUNCHALZ rope"
            yield from self.wait_for(lambda: self.row["locomotion"] == "4", 2.3, "up")
        self.checkpoint("grabbed lower BUNCHALZ rope")
        self.phase = "climb lower rope"
        yield from self.wait_for(lambda: self.f("player_y") > 29.0, 9, "up")
        self.checkpoint("at upper end of lower rope")
        yield from self.aim_rope(math.pi)
        yield from self.hold(.095, "ctrl")
        self.phase = "jump between the two original ropes"
        yield from self.wait_for(lambda: self.row["locomotion"] != "4", .7)
        deadline = self.t + 1.75
        while self.t < deadline and not (self.row["locomotion"] == "4" and self.f("player_z") > 351.3):
            yield from self.air_point(87.47, 352.13, duration=.025, jump_hold=0)
        if self.row["locomotion"] != "4" or self.f("player_z") < 351.3:
            raise ValueError("missed the upper rope")
        self.checkpoint("grabbed upper BUNCHALZ rope")
        self.phase = "climb upper rope to the key shelf"
        yield from self.wait_for(lambda: self.f("player_y") > 36.4, 9, "up")
        yield from self.aim_rope(0)
        yield from self.hold(.095, "ctrl")
        yield from self.wait_for(lambda: self.row["locomotion"] != "4", .7)
        yield from self.air_point(88.08, 346.65, duration=1.24, jump_hold=0)
        yield from self.hold(.31)
        self.checkpoint("key shelf")
        if not 31.5 < self.f("player_y") < 32.4:
            raise ValueError("missed BUNCHALZ key shelf")
        before = self.f("score")
        yield from self.point(87.73, 345.75, True, tol=.22)
        yield from self.hold(.3)
        self.checkpoint("BLOWKEYZ pickup")
        if self.f("score") != before + 100:
            raise ValueError("the original BLOWKEYZ pickup did not award 100 points")






control = CatCavesWindKey().control


def verify(output, *, end_room="BUNCHALZ", end_score="13800", end_treasure="8"):
    """Require the original wind-key pickup after the flooded pipe and both ropes."""
    verify_second(output, end_room=end_room, end_score=end_score, end_treasure=end_treasure)
    end = json.loads((output / "report.json").read_text())
    end_tick = int(end["tick"])
    underwater = lower_rope = upper_rope = False
    pickup = None
    with (output / "campaign.csv").open(newline="") as file:
        for row in csv.DictReader(file):
            tick = int(row["tick"])
            if tick > end_tick:
                break
            if row["room"] == "CPPIPEZ":
                underwater |= row["locomotion"] == "2" and float(row["player_y"]) < 14
            elif row["room"] == "BUNCHALZ":
                if row["locomotion"] == "4":
                    z = float(row["player_z"])
                    lower_rope |= 347.2 < z < 348.2
                    upper_rope |= 351.3 < z < 352.4
                if pickup is None and row["score"] == "13800":
                    pickup = tick
    if not (underwater and lower_rope and upper_rope and pickup):
        raise ValueError("missing submerged pipe, both original ropes, or the wind-key award")
    last_key_tick = None
    with (output / "entities.csv").open(newline="") as file:
        for row in csv.DictReader(file):
            tick = int(row["tick"])
            if tick > end_tick:
                break
            if (row["room"] == "BUNCHALZ" and row["home_room"] == "BUNCHALZ"
                    and not row["id"] and row["x"]
                    and abs(float(row["x"]) - 87.734) < .12
                    and abs(float(row["z"]) - 345.746) < .12
                    and 32.3 < float(row["y"]) < 32.95):
                last_key_tick = tick
    if last_key_tick is None or pickup - last_key_tick != 1:
        raise ValueError("missing the original wind-key object at the pickup tick")
