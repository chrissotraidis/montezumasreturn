"""Cross the entire original Cat Caves map and reach the Jaguar checkpoint."""

import csv
import json
import math

from fixtures.cat_caves_high_balloon import CatCavesHighBalloon, verify_second_grab
from fixtures.cat_caves_balloon import verify_balloon_trace
from fixtures.cat_caves_main_door import verify_sockets_trace
from fixtures.cat_caves_third_key import verify_third_trace
from fixtures.cat_caves_wind_gate import verify_gate_trace
from fixtures.cat_caves_wind_key import verify as verify_wind


class CatCavesCheckpoint(CatCavesHighBalloon):
    def play(self):
        yield from self.first_balloon()
        yield from self.high_balloon()
        yield from self.far_balloon()

    def bally_slider(self, x, nominal_y):
        return next(float(e["z"]) for e in self.frame.entities.get("", ()) if
                    e["home_room"] == "BALLY" and e["x"] and e["y"]
                    and abs(float(e["x"]) - x) < .035
                    and abs(float(e["y"]) - nominal_y) < .035)

    def bally_jump_slider(self, x, nominal_y):
        self.phase = f"wait for slider x={x}"
        prior = self.bally_slider(x, nominal_y)
        deadline = self.t + 7
        while self.t < deadline:
            z = self.bally_slider(x, nominal_y)
            if z > 315.85 and z > prior:
                break
            prior = z
            yield ()
        else:
            raise ValueError("missed slider phase")
        self.checkpoint("jump to " + self.phase)
        yield from self.air_point(x, 316.44, duration=1.15, jump_hold=.83, heading=math.pi / 2)
        yield from self.hold(.12)
        self.checkpoint(f"landed on BALLY slider x={x}")
        if (abs(self.f("player_y") - nominal_y - .646) > .36
                or abs(self.f("player_x") - x) > 1.1):
            raise ValueError("missed the BALLY slider")

    def far_balloon(self):
        self.phase = "second balloon over the low beam"
        yield from self.wait_for(lambda: self.f("player_x") > 222.3, 24)
        self.checkpoint("second balloon passed the low beam")
        if self.row["locomotion"] != "5":
            raise ValueError("lost the balloon before reaching the far platform")
        yield from self.hold(.54, "z")
        self.phase = "second balloon dismount onto far platform"
        yield from self.wait_for(lambda: self.f("player_x") > 226.56, 5)
        self.checkpoint("start second balloon dismount")
        yield from self.hold(.10, "ctrl", "z")
        yield from self.wait_for(lambda: self.row["locomotion"] != "5", .65)
        yield from self.air_point(229.31, 317.66, duration=1.55, jump_hold=0, heading=math.pi / 2)
        self.checkpoint("far BALLY middle platform")
        if self.f("player_y") < -6.25:
            raise ValueError("missed far BALLY platform")
        yield from self.air_point(230.0, 316.50, duration=1.08, jump_hold=0, heading=math.pi / 2)
        for x, nominal_y in ((233.892, -6.355), (236.892, -5.355),
                             (239.892, -4.355), (242.892, -3.355)):
            yield from self.bally_jump_slider(x, nominal_y)
        self.phase = "jump to BALLY exit bumper"
        bounced = False
        for keys in self.air_point(246.62, 316.66, duration=1.68, jump_hold=.81, heading=math.pi / 2):
            p = self.frame.entities["PLAYER"][0]
            if self.f("player_x") > 245.1 and float(p["vy"]) > 8:
                bounced = True
                break
            yield keys
        self.checkpoint("BALLY end bumper")
        if not bounced:
            raise ValueError("did not hit BALLY end bumper")
        yield from self.air_point(247.22, 321.4, duration=1.95, jump_hold=0, heading=math.pi / 2)
        self.checkpoint("BALLY exit shelf")
        if self.f("player_y") < 3.6:
            raise ValueError("missed BALLY exit shelf")
        yield from self.air_point(247.23, 327.11, duration=2.13, jump_hold=0, heading=math.pi / 2)
        yield from self.hold(1.0)
        yield from self.air_point(247.23, 330.75, duration=1.30, jump_hold=0, heading=math.pi / 2)
        self.checkpoint("reached the original Cat Caves boss checkpoint", ("Z",))

control = CatCavesCheckpoint().control


def verify_checkpoint_trace(output, end_tick):
    verify_gate_trace(output, end_tick)
    verify_third_trace(output, end_tick)
    verify_sockets_trace(output, end_tick)
    verify_balloon_trace(output, end_tick)
    verify_second_grab(output, end_tick)
    low, high = None, None
    with (output / "entities.csv").open(newline="") as file:
        for row in csv.DictReader(file):
            if int(row["tick"]) > end_tick:
                break
            if row["room"] == "BALLY" and row["id"] == "BALDOOR" and row["y"]:
                y = float(row["y"])
                low = y if low is None else min(low, y)
                high = y if high is None else max(high, y)
    if low is None or high - low < 2:
        raise ValueError("missing the original balloon exit door opening")


def verify(output):
    verify_wind(output, end_room="Z", end_score="22400", end_treasure="19")
    end = json.loads((output / "report.json").read_text())
    verify_checkpoint_trace(output, int(end["tick"]))
    if not 330 < float(end["player_z"]) < 331 or float(end["health"]) < .6:
        raise ValueError("did not cross BALLY into the original checkpoint and reach its fruit")
