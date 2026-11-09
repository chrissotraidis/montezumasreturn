"""Climb the original BALLY risers and catch the balloon above its low beam."""

import csv
import json
import math

from fixtures.cat_caves_balloon import CatCavesBalloon, verify_balloon_trace
from fixtures.cat_caves_main_door import verify_sockets_trace
from fixtures.cat_caves_third_key import verify_third_trace
from fixtures.cat_caves_wind_gate import verify_gate_trace
from fixtures.cat_caves_wind_key import verify as verify_wind


class CatCavesHighBalloon(CatCavesBalloon):
    def play(self):
        yield from super().play()
        yield from self.high_balloon()
        yield from self.hold(6)
        self.checkpoint("second balloon glide")

    def bally_riser(self, x, nominal_y):
        return next(float(e["y"]) for e in self.frame.entities.get("", ()) if
                    e["home_room"] == "BALLY" and e["x"] and e["y"]
                    and abs(float(e["x"]) - x) < .035
                    and abs(float(e["z"]) - 326.844) < .035
                    and abs(float(e["y"]) - nominal_y) < 2.55)

    def bally_jump_riser(self, x, nominal_y):
        self.phase = f"wait for riser at x={x}, nominal y={nominal_y}"
        prior = self.bally_riser(x, nominal_y)
        deadline = self.t + 7
        while self.t < deadline:
            height = self.bally_riser(x, nominal_y)
            if height < nominal_y - 1.85 and height < prior:
                break
            prior = height
            yield ()
        else:
            raise ValueError("missed riser phase")
        self.checkpoint("jump to " + self.phase)
        yield from self.air_point(x, 326.84, duration=1.08, jump_hold=.74, heading=math.pi / 2)
        yield from self.hold(.12)
        self.checkpoint(f"landed on BALLY riser at nominal y={nominal_y}")
        if (abs(self.f("player_y") - self.bally_riser(x, nominal_y) - .646) > .35
                or abs(self.f("player_x") - x) > 1.1):
            raise ValueError("missed the BALLY riser")

    def high_balloon(self):
        self.phase = "ride the balloon to the first middle shelf"
        yield from self.wait_for(lambda: self.f("player_x") > 197.55, 20)
        yield from self.hold(.56, "x")
        self.checkpoint("moved along the original balloon handle")
        # Horizontal rope mode flips the camera, but Max still faces east.
        # Keep the physical heading for the dismount and the next jumps.
        self.phase = "release onto the middle BALLY platform"
        yield from self.wait_for(lambda: self.f("player_x") > 200.30, 5)
        self.checkpoint("start first balloon dismount")
        yield from self.hold(.10, "ctrl", "x")
        yield from self.wait_for(lambda: self.row["locomotion"] != "5", .65)
        yield from self.air_point(203.43, 326.52, duration=1.48, jump_hold=0, heading=math.pi / 2)
        self.checkpoint("first BALLY middle platform")
        if self.f("player_y") < -.25:
            raise ValueError("missed the BALLY middle platform")
        # Take the first available cycle; the empty balloon drifts west.
        for x, nominal_y in ((200.892, 1.144), (203.892, 5.144),
                             (200.892, 9.144), (197.892, 13.144)):
            yield from self.bally_jump_riser(x, nominal_y)
        self.phase = "highest BALLY riser"
        yield from self.wait_for(lambda: self.bally_riser(197.892, 13.144) > 15.59, 6)
        yield from self.air_point(195.5, 324.08, duration=1.1, jump_hold=.94, heading=math.pi / 2)
        yield from self.hold(.18)
        self.checkpoint("high BALLY bridge")
        if self.f("player_y") < 17.15:
            raise ValueError("missed the high BALLY bridge")
        yield from self.air_point(195.4, 322.23, duration=.84, jump_hold=0, heading=math.pi / 2)
        yield from self.air_point(196.18, 322.17, duration=1.06, jump_hold=.71, heading=math.pi / 2)
        self.checkpoint("lined up second balloon grab")
        self.phase = "grab the balloon at the high bridge"
        start = self.t
        while self.t < start + 2.1 and self.row["locomotion"] != "5":
            balloon = next(e for e in self.frame.entities["BALLOON"] if e["x"])
            bx, bz = float(balloon["x"]), float(balloon["z"])
            yield from self.air_point(bx, bz, duration=.026,
                                      jump_hold=.06 if self.t < start + .94 else 0, heading=math.pi / 2)
        self.checkpoint("second balloon grab")
        if self.row["locomotion"] != "5":
            raise ValueError("missed the second balloon grab")


control = CatCavesHighBalloon().control


def verify_second_grab(output, end_tick):
    positions = 0
    with (output / "campaign.csv").open(newline="") as file:
        for row in csv.DictReader(file):
            if int(row["tick"]) > end_tick:
                break
            if row["room"] != "BALLY":
                continue
            x, y, z = (float(row["player_" + axis]) for axis in "xyz")
            if positions == 0 and row["locomotion"] == "5" and 197 < x < 201 and y > 6:
                positions = 1
            elif positions == 1 and row["locomotion"] == "1" and 202 < x < 205 and y < .1 and z > 325:
                positions = 2
            elif positions == 2 and row["locomotion"] == "1" and 194 < x < 197 and y > 17:
                positions = 3
            elif positions == 3 and row["locomotion"] == "5" and 195 < x < 198 and y > 17:
                positions = 4
    if positions != 4:
        raise ValueError("missing the first balloon dismount, bridge climb, or second grab")


def verify(output):
    verify_wind(output, end_room="BALLY", end_score="22400", end_treasure="19")
    end = json.loads((output / "report.json").read_text())
    end_tick = int(end["tick"])
    verify_gate_trace(output, end_tick)
    verify_third_trace(output, end_tick)
    verify_sockets_trace(output, end_tick)
    verify_balloon_trace(output, end_tick)
    verify_second_grab(output, end_tick)
    if end["locomotion"] != "5" or float(end["player_x"]) < 209 or float(end["player_y"]) < 9:
        raise ValueError("the second balloon ride did not reach the high approach to the beam")
