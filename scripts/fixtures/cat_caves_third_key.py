"""Earn all three stock Cat Caves keys and walk out of the third chamber."""

import csv
import json

from fixtures.cat_caves_wind_gate import CatCavesWindGate, verify_gate_trace
from fixtures.cat_caves_wind_key import verify as verify_wind
from fixtures.temple_boss import TempleBoss


class CatCavesThirdKey(CatCavesWindGate):
    def play(self):
        yield from super().play()
        yield from self.third_key()
        yield from self.leave_pushz()

    def third_key(self):
        yield from self.point(-6.78, 235.75, tol=.24)
        yield from self.point(-9.62, 235.75, tol=.24)
        self.phase = "PZKING chamber trigger"
        yield from self.wait_for(lambda: self.enemy("PZKING") is not None, 4)
        self.checkpoint("awoke PZKING")
        before = self.f("score")
        self.may_respawn = True
        yield from self.fight_third_keyholder()
        self.phase = "PZKING original award"
        yield from self.wait_for(lambda: self.f("score") >= before + 2500, 6)
        self.checkpoint("PZKING defeated")
        self.phase = "approach third original KEY drop"
        deadline = self.t + 11
        while self.t < deadline and self.f("score") < before + 2600:
            key = next((e for name in ("KEY", "PZKEY") for e in self.frame.entities.get(name, ()) if
                        e["home_room"] == "PUSHZ" and e["active"] == "1" and e["x"]), None)
            if key:
                yield from self.air_point(float(key["x"]), float(key["z"]), duration=.10,
                                          jump_hold=0)
            else:
                yield ()
        if self.f("score") < before + 2600:
            raise ValueError("third KEY not collected")
        yield from self.hold(2.4)
        self.may_respawn = False
        self.checkpoint("third KEY collected and east door opened")

    def fight_third_keyholder(self):
        yield from TempleBoss.fight(self, "PZKING", 85)

    def leave_pushz(self):
        yield from self.point(-9.65, 235.75, tol=.22)
        yield from self.point(-4.9, 235.75, tol=.22)
        yield from self.point(-2.3, 235.76, tol=.22)
        yield from self.point(1.16, 235.78, tol=.22)
        self.checkpoint("returned to BLOW2UP", ("BLOW2Z",))


control = CatCavesThirdKey().control


def verify_third_trace(output, end_tick):
    with (output / "campaign.csv").open(newline="") as file:
        pickup = next((int(row["tick"]) for row in csv.DictReader(file)
                       if row["room"] == "PUSHZ" and row["score"] == "19400"), None)
    if pickup is None or pickup >= end_tick:
        raise ValueError("missing the original third key award")
    before_key, after_key, closed, released = set(), set(), set(), set()
    defeated = False
    with (output / "entities.csv").open(newline="") as file:
        for row in csv.DictReader(file):
            tick = int(row["tick"])
            if tick > end_tick:
                break
            if row["room"] != "PUSHZ" or row["home_room"] != "PUSHZ":
                continue
            name, obj = row["id"], row["object"]
            if name == "KEY" and row["x"]:
                if tick < pickup and row["active"] == "1":
                    before_key.add(obj)
                if tick >= pickup and row["active"] == "0":
                    after_key.add(obj)
            elif name == "KMASK":
                if tick < pickup and row["active"] == "1":
                    closed.add(obj)
                if tick >= pickup and row["active"] == "0":
                    released.add(obj)
            elif name == "PZKING" and row["health"]:
                defeated |= tick < pickup and float(row["health"]) <= 0
    if not (defeated and before_key & after_key and closed & released):
        raise ValueError("missing PZKING defeat, third key pickup, or east exit release")


def verify(output):
    verify_wind(output, end_room="BLOW2Z", end_score="19400", end_treasure="13")
    end = json.loads((output / "report.json").read_text())
    end_tick = int(end["tick"])
    verify_gate_trace(output, end_tick)
    verify_third_trace(output, end_tick)
    if not (0 < float(end["player_x"]) < 3 and float(end["player_y"]) > 45.8):
        raise ValueError("did not leave the third chamber onto the original elevator")
