"""Reach the original Cat Caves balloon and ride its handle east."""

import csv
import json
import math

from fixtures.cat_caves_main_door import CatCavesMainDoor, verify_sockets_trace
from fixtures.cat_caves_third_key import verify_third_trace
from fixtures.cat_caves_wind_gate import verify_gate_trace
from fixtures.cat_caves_wind_key import verify as verify_wind


class CatCavesBalloon(CatCavesMainDoor):
    def play(self):
        yield from self.first_balloon()

    def first_balloon(self):
        yield from super().play()
        yield from self.cross_main_door()
        yield from self.drop_balloon_room()
        yield from self.launch_balloon()
        yield from self.hold(3)
        self.checkpoint("rode the original balloon")

    def launch_balloon(self):
        yield from self.air_point(153.57, 322.13, duration=.94, jump_hold=0)
        self.checkpoint("braked above the BALLYUP pad")
        self.phase = "BALLYUP bottom bounce"
        yield from self.wait_for(lambda: float(self.frame.entities["PLAYER"][0]["vy"]) > 20, 5)
        self.checkpoint("original BALLYUP bounce")
        # The first pad reaches the lower west shelf. Rotate while
        # steering there so the second pad can launch Max east promptly.
        first_bounce = self.t
        for keys in self.air_point(149.20, 322.20, duration=2.53, jump_hold=0):
            error = math.remainder(math.pi / 2 - self.f("yaw"), math.tau)
            if abs(error) > .07:
                keys.append("right" if error > 0 else "left")
            yield keys
        self.checkpoint("descending to the west BALLYUP bumper")
        self.phase = "BALLYUP west shelf bounce"
        yield from self.wait_for(lambda: self.t > first_bounce + 2.1 and
                                 self.f("player_y") > 8.9 and
                                 float(self.frame.entities["PLAYER"][0]["vy"]) > 20, 4)
        self.checkpoint("second BALLYUP bounce")
        yield from self.air_point(162.38, 322.20, duration=3.64, jump_hold=0)
        self.checkpoint("BALLYUP east shelf")
        if self.f("player_y") < 20.9:
            raise ValueError("missed the east BALLYUP shelf")
        yield from self.aim(math.pi / 2)
        yield from self.point(165.51, 322.21, tol=.20)
        yield from self.point(168.22, 322.18, True, tol=.24, seconds=1.4)
        self.checkpoint("BALLY balloon launch shelf", ("BALLY",))
        yield from self.point(169.81, 322.22, tol=.19)
        self.phase = "catch the original balloon handle"
        start = self.t
        while self.t < start + 1.8 and self.row["locomotion"] != "5":
            balloon = next((e for e in self.frame.entities.get("BALLOON", ())
                            if e["active"] == "1" and e["x"]), None)
            bx, bz = ((float(balloon["x"]), float(balloon["z"])) if balloon
                      else (173.50, 322.28))
            yield from self.air_point(bx, bz, duration=.026,
                                      jump_hold=.05 if self.t < start + .73 else 0)
        self.checkpoint("after balloon interception attempt")
        if self.row["locomotion"] != "5":
            raise ValueError("did not catch the original balloon handle")


control = CatCavesBalloon().control


def verify_balloon_trace(output, end_tick):
    low_bounce = high_bounce = False
    with (output / "entities.csv").open(newline="") as file:
        for row in csv.DictReader(file):
            tick = int(row["tick"])
            if tick > end_tick:
                break
            if row["room"] == "BALLYUP" and row["id"] == "PLAYER" and row["vy"]:
                if float(row["vy"]) > 20:
                    y = float(row["y"])
                    low_bounce |= -8 < y < -5.5
                    high_bounce |= 9 < y < 11.5
    if not (low_bounce and high_bounce):
        raise ValueError("missing the original pair of BALLYUP bounces")


def verify(output):
    verify_wind(output, end_room="BALLY", end_score="22400", end_treasure="19")
    end = json.loads((output / "report.json").read_text())
    end_tick = int(end["tick"])
    verify_gate_trace(output, end_tick)
    verify_third_trace(output, end_tick)
    verify_sockets_trace(output, end_tick)
    verify_balloon_trace(output, end_tick)
    if end["locomotion"] != "5" or float(end["player_x"]) < 178:
        raise ValueError("did not hold the original balloon as it moved east")
