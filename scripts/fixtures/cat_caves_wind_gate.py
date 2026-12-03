"""Use the original wind key to reach the third Cat Caves keyholder."""

import csv
import json
import math

from fixtures.cat_caves_wind_key import verify as verify_wind
from fixtures.cat_caves_wind_return import CatCavesWindReturn


class CatCavesWindGate(CatCavesWindReturn):
    def play(self):
        yield from super().play()
        yield from self.climb_wind_platforms()
        yield from self.revisit_stalactites()
        yield from self.enter_pushz()

    def board_south_wind(self):
        # Jump while Max is still standing on the flat deck.
        yield from super().board_south_wind(dwell=.98)

    def climb_wind_platforms(self):
        yield from self.air_point(117.30, 301.05, duration=1.17, jump_hold=.9)
        yield from self.hold(.20)
        self.checkpoint("lower middle wind platform")
        if not 38.10 < self.f("player_y") < 38.55:
            raise ValueError("missed lower middle wind platform")
        self.phase = "line up upper middle wind platform"
        yield from self.wait_for(lambda: 3.9 < abs(self.wind_platform(38.393)[0] - self.f("player_x")) < 4.55,
                                 18)
        upper_x, upper_z = self.wind_platform(38.393)
        side = math.copysign(1, upper_x - self.f("player_x"))
        self.checkpoint(f"jump toward upper middle platform at {(upper_x, upper_z)}")
        yield from self.air_point(upper_x - side * 1.75, 300.94, duration=1.14, jump_hold=.9)
        yield from self.hold(.22)
        self.checkpoint("upper middle wind platform")
        if not 39.05 < self.f("player_y") < 39.55:
            raise ValueError("missed upper middle wind platform")
        self.phase = "line up east wind platform"
        yield from self.wait_for(lambda: 3.78 < self.f("player_z") - self.wind_platform(39.239)[1] < 4.40
                                 and abs(self.f("player_x") - 126.867) < 2.55, 24)
        east_x, east_z = self.wind_platform(39.239)
        self.checkpoint(f"jump toward east platform at {(east_x, east_z)}")
        yield from self.air_point(126.57, east_z + 1.25, duration=1.15, jump_hold=.83)
        yield from self.hold(.22)
        self.checkpoint("east wind platform from south")
        if not 39.96 < self.f("player_y") < 40.40:
            raise ValueError("missed east wind platform from south")
        east_z = self.wind_platform(39.239)[1]
        yield from self.air_point(128.12, east_z + 1.30, duration=.85, jump_hold=0)
        yield from self.aim(-.66)
        self.phase = "align east platform with west platform"
        last_x = self.wind_platform(40.208)[0]
        deadline = self.t + 26
        while self.t < deadline:
            west_x = self.wind_platform(40.208)[0]
            if west_x > last_x and 124.38 < west_x < 124.79 and 293.8 < self.f("player_z") < 295.1:
                break
            last_x = west_x
            yield from self.wind_alignment_step()
        else:
            raise ValueError("east and west wind platform timing did not align")
        self.checkpoint("repeat east-to-west platform transfer")
        yield from self.point(125.55, 291.88, True, tol=.28, seconds=.76)
        yield from self.hold(.20)
        self.checkpoint("west wind platform")
        if not 40.9 < self.f("player_y") < 41.5:
            raise ValueError("did not land on BLHL1")
        yield from self.hold(.55)
        yield from self.aim(-.90)
        self.phase = "ride BLHL1 west"
        yield from self.wait_for(lambda: self.f("player_x") < 112.6, 11)
        yield from self.leave_west_wind_platform()

    def leave_west_wind_platform(self):
        yield from self.point(108.1, 288.7, True, tol=.25, seconds=1.12)

    def wind_alignment_step(self):
        yield ()

    def revisit_stalactites(self):
        yield from self.point(108.0, 284.6)
        self.checkpoint("weapon hall",("WTPNHALZ",))
        yield from self.point(107.45, 280.7)
        yield from self.point(107.52, 278.1)
        yield from self.point(101.2, 278.0)
        yield from self.point(99.13, 275.4)
        self.checkpoint("stalactite hall",("STALFALZ",))
        yield from self.point(98.55, 271.7)
        yield from self.point(98.05, 265.2)
        yield from self.point(96.44, 261.4)
        yield from self.point(94.12, 254.16)
        yield from self.climb_lowered_steps()
        yield from self.point(72.0, 245.35)
        yield from self.point(68.4, 245.33)
        self.checkpoint("reached second Tony",("CCBHALLZ",))

    def climb_lowered_steps(self, last="exit ledge"):
        # Reuse the already lowered steps. Set up the first jump further
        # back so the bevel does not hit Max before the jump reaches its top.
        yield from self.air_point(92.075, 255.755, duration=1.30, jump_hold=0)
        yield from self.aim(-.081)
        self.checkpoint("lined up the existing stalactite steps")
        yield from self.point(91.8, 252.35, True, tol=.34, seconds=1.25)
        yield from self.hold(.25)
        self.checkpoint("reused first stalactite")
        if self.f("player_y") < 33.35:
            raise ValueError("did not land on existing first stalactite")
        for x, z, heading, tx, tz, floor, label in (
            (92.215, 251.483, -.081, 91.85, 247.92, 34.13, "stalactite 2"),
            (90.437, 248.198, -2.019, 87.82, 249.68, 34.92, "stalactite 3"),
            (87.292, 249.709, -.742, 85.01, 247.05, 35.53, "stalactite 4"),
            (84.627, 246.799, -2.019, 81.91, 248.20, 36.04, "stalactite 5"),
            (81.179, 248.455, -1.464, 77.89, 248.0, 36.34, "exit ledge"),
        ):
            yield from self.air_point(x, z, duration=1.06, jump_hold=0)
            yield from self.aim(heading)
            self.checkpoint("lined up " + label)
            yield from self.point(tx, tz, True, tol=.34, seconds=1.25)
            yield from self.hold(.25)
            self.checkpoint("reused " + label)
            if self.f("player_y") < floor:
                raise ValueError("did not land on " + label)
            if label == last:
                return

    def enter_pushz(self):
        yield from self.point(64.55, 244.95)
        yield from self.point(60.02, 244.55)
        yield from self.point(60.15, 240.30)
        yield from self.point(59.15, 235.86)
        yield from self.point(57.3, 235.80)
        yield from self.point(54.15, 235.80)
        self.checkpoint("BLOW2Z socket approach", ("BLOW2Z",))
        yield from self.point(53.29, 235.80, tol=.19, seconds=2)
        yield from self.hold(3.4)
        self.checkpoint("applied BLOWKEYZ to the original wind gate")
        if not any(e["active"] == "0" for e in self.frame.entities.get("BLOWACT", ())):
            raise ValueError("the wind gate did not accept the original key")
        yield from self.aim(-1.56)
        yield from self.point(52.16, 235.78, tol=.17, seconds=.9)
        self.checkpoint("entered the wind channel")
        self.phase = "ride the westbound wind"
        yield from self.wait_for(lambda: self.f("player_x") < 7.9, 7)
        self.checkpoint("left the westbound wind")
        yield from self.air_point(2.15, 235.81, duration=1.22, jump_hold=0)
        self.checkpoint("west elevator")
        if not 29.4 < self.f("player_y") < 36.0:
            raise ValueError("missed BLOW2UP after the wind")
        self.phase = "ride BLOW2UP to the third keyholder"
        yield from self.wait_for(lambda: self.f("player_y") > 45.78, 14)
        yield from self.point(-2.24, 235.8, tol=.22, seconds=2.4)
        self.checkpoint("entered PUSHZ", ("PUSHZ",))


control = CatCavesWindGate().control


def verify_gate_trace(output, end_tick):
    """Require the original socket to release and the original elevator to rise."""
    socket = {}
    lift_y = {}
    with (output / "entities.csv").open(newline="") as file:
        for row in csv.DictReader(file):
            if int(row["tick"]) > end_tick:
                break
            if row["room"] != "BLOW2Z" or row["home_room"] != "BLOW2Z":
                continue
            if row["id"] == "BLOWACT":
                socket.setdefault(row["object"], set()).add(row["active"])
            if row["id"] == "BLOW2UP" and row["y"]:
                lift_y.setdefault(row["object"], []).append(float(row["y"]))
    if not any(value == {"0", "1"} for value in socket.values()):
        raise ValueError("missing the original wind gate unlock")
    if not any(min(values) < 29.2 and max(values) > 44.7 for values in lift_y.values()):
        raise ValueError("missing the original wind elevator lift")


def verify(output):
    verify_wind(output, end_room="PUSHZ", end_score="16800", end_treasure="13")
    end = json.loads((output / "report.json").read_text())
    verify_gate_trace(output, int(end["tick"]))
