"""Earn Cat Caves' second key and open its original escape hatch."""

import csv
import json

from fixtures.cat_caves import verify as verify_key
from fixtures.cat_caves_turtle import CatCavesTurtle
from fixtures.temple_boss import TempleBoss


class CatCavesSecondKey(CatCavesTurtle):
    may_respawn = False

    def control(self, frame):
        # The original chamber checkpoint can restore Max for another attempt.
        row = frame.campaign
        if self.may_respawn and row and 0 < int(row["lives"]) < self.start_lives:
            self.start_lives = int(row["lives"])
        return super().control(frame)

    def play(self):
        yield from super().play()
        yield from self.second_key()

    def second_key(self):
        yield from self.point(54.98, 329.90, tol=.24, seconds=4)
        yield from self.point(55.43, 331.46, tol=.19)
        yield from self.aim(3.13)
        yield from self.point(55.45, 333.8)
        self.checkpoint("CFHALLZ tunnel", ("CFHALLZ",))
        # The wall projects into the middle of CFHALLZ; pass on its west side.
        yield from self.point(53.02, 333.61, tol=.23)
        yield from self.point(53.05, 335.59, tol=.23)
        yield from self.point(54.61, 335.84, tol=.25)
        yield from self.point(55.46, 336.29, tol=.24)
        yield from self.point(55.45, 337.4)
        self.checkpoint("entered CPPUSHZ", ("CPPUSHZ",))
        yield from self.point(55.42, 342.16, seconds=3)
        yield from self.point(55.41, 345.48, seconds=2)
        before = self.f("score")
        self.may_respawn = True
        yield from self.fight_second_keyholder()
        self.phase = "CPKING original award"
        yield from self.wait_for(lambda: self.f("score") >= before + 2500, 5)
        self.checkpoint("CPKING defeated")
        self.phase = "approach second original KEY drop"
        deadline = self.t + 10
        while self.t < deadline and self.f("score") < before + 2600:
            key = next((e for e in self.frame.entities.get("KEY", ()) if
                        e["home_room"] == "CPPUSHZ" and e.get("enabled",e["active"]) == "1" and e["x"]), None)
            if key:
                yield from self.air_point(float(key["x"]), float(key["z"]), duration=.10,
                                          jump_hold=0)
            else:
                yield ()
        if self.f("score") < before + 2600:
            raise ValueError("second KEY not collected")
        yield from self.hold(1.5)
        self.may_respawn = False
        self.checkpoint("second KEY collected and hatch opened")

    def fight_second_keyholder(self):
        yield from TempleBoss.fight(self, "CPKING", 64)




control = CatCavesSecondKey().control


def verify(output, *, end_room="CPPUSHZ", end_score="10200", end_treasure="2"):
    """Require CPKING's real drop and the original hatch release."""
    verify_key(output, end_room=end_room, end_score=end_score, end_lives="2")
    end = json.loads((output / "report.json").read_text())
    end_tick = int(end["tick"])
    with (output / "campaign.csv").open(newline="") as file:
        pickup = next((int(row["tick"]) for row in csv.DictReader(file)
                       if row["room"] == "CPPUSHZ" and row["score"] == "10200"), None)
    if pickup is None or pickup >= end_tick or end["treasure"] != end_treasure:
        raise ValueError("missing original second key award")
    active_key, collected_key, closed_hatch, open_hatch = set(), set(), set(), set()
    defeated = False
    with (output / "entities.csv").open(newline="") as file:
        for row in csv.DictReader(file):
            tick = int(row["tick"])
            if tick > end_tick:
                break
            if row["home_room"] != "CPPUSHZ" or row["room"] != "CPPUSHZ":
                continue
            name, obj = row["id"], row["object"]
            if name == "KEY" and row["x"]:
                if tick < pickup and row["active"] == "1":
                    active_key.add(obj)
                if tick >= pickup and row["active"] == "0":
                    collected_key.add(obj)
            elif name == "PREVENT":
                if tick < pickup and row["active"] == "1":
                    closed_hatch.add(obj)
                if tick > pickup and row["active"] == "0":
                    open_hatch.add(obj)
            elif name == "CPKING" and row["health"]:
                defeated |= tick < pickup and float(row["health"]) <= 0
    if not (defeated and active_key & collected_key and closed_hatch & open_hatch):
        raise ValueError("missing CPKING defeat, original key pickup, or hatch release")
