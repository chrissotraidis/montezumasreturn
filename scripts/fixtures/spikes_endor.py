"""Use the original water key, enter lower ENDOR, and grab the bull's ring."""

import csv
import json
import math

from fixtures.spikes_water_key import SpikesWaterKey, verify_water_key_trace


class SpikesEndor(SpikesWaterKey):
    rope_locomotion = "5"
    def after_boppers(self):
        yield from super().after_boppers()
        yield from self.reach_lower_key_room()
        yield from self.reach_duh()
        yield from self.swim_to_endor()
        yield from self.grab_ring()

    def position(self, name, axis):
        return next(float(e[axis]) for e in self.frame.entities[name]
                    if e["home_room"] == self.room and e[axis])

    def swim_to_endor(self):
        self.phase="follow DUH to the original diver passage"
        for x,z,t in ((103.60,25.85,2.35),(102.81,28.61,1.12),
                      (101.32,30.74,1.05),(98.64,31.58,1.17)):
            yield from self.steer((x,z),t)
        for keys in self.steer((95.06,31.59),2.2):
            if self.row["locomotion"]=="2":
                break
            yield keys
        yield from self.wait_for(lambda: self.row["locomotion"]=="2",2.4)
        self.phase="dive below the original DIVER roof"
        yield from self.swim_until(92.12,-11.34,31.57,9,
                                  lambda: self.f("player_y") < -10.86 and self.f("player_x") < 92.64)
        yield from self.swim_until(86.21,-12.08,31.75,9,lambda: self.f("player_x") < 86.5)
        self.phase="swim north to UP"
        yield from self.swim_until(86.22,-11.97,26.8,8,lambda:self.room=="UP")
        self.checkpoint("entered original UP",("UP",))
        yield from self.swim_until(86.18,-10.85,22.93,8,lambda:self.f("player_z")<23.15)
        self.phase="surface into GASP and refill the air meter"
        yield from self.swim_until(86.18,-5.86,22.94,8,lambda:self.room=="GASP")
        yield from self.from_gasp()

    def from_gasp(self):
        for keys in self.swim_to(86.18,-1.61,23.80,2.25):
            if self.f("air")>.98:
                break
            yield keys
        self.checkpoint("reached upper original GASP",("GASP",))
        self.phase="dive into the original TANK entrance"
        yield from self.aim(math.pi)
        if self.row["locomotion"]=="3":
            yield from self.wait_for(lambda:self.row["locomotion"]=="2",3,"ctrl","up")
        yield from self.swim_until(86.23,-3.47,26.2,8,lambda:self.room=="TANK")
        self.checkpoint("entered original TANK",("TANK",))
        if self.f("air") < .80:
            self.phase="breathe at the original TANK pool surface"
            yield from self.swim_until(86.58,-3.84,29.72,8,lambda:self.f("player_z")>29.45)
            yield from self.swim_until(86.60,-2.17,30.08,9,lambda:self.f("air")>.98)
            self.checkpoint("replenished air at original TANK pool surface",("TANK",))
            yield from self.aim(math.pi)
            if self.row["locomotion"]=="3":
                yield from self.wait_for(lambda:self.row["locomotion"]=="2",3,"ctrl","up")
        self.phase="use the original water key at the wheel"
        yield from self.swim_until(87.60,-5.59,30.10,10,lambda:self.f("player_z")>29.85)
        yield from self.swim_until(87.68,-7.94,32.73,8,
                                   lambda:self.f("player_y") < -7.60 and self.f("player_z")>32.52)
        yield from self.swim_until(87.68,-7.96,33.01,5,
                                   lambda:self.position("WATWHEEL","x") < 88.60)
        self.checkpoint("the original water wheel started")
        yield from self.wait_for(lambda:self.position("WATWHEEL","x")<86.0,9)
        self.checkpoint("original water wheel cleared the passage")
        self.phase="swim through the open shaft to Endor"
        yield from self.swim_until(88.81,-7.31,34.25,9,lambda:self.room=="UPTO")
        self.checkpoint("entered original UPTO",("UPTO",))
        yield from self.swim_until(88.83,.60,35.80,10,lambda:self.room=="ENDOR")
        if self.row["locomotion"] in ("2","3"):
            yield from self.aim(math.pi)
            yield from self.wait_for(lambda:self.row["locomotion"]=="1",5,"ctrl","up")
        self.checkpoint("surfaced into lower original Endor",("ENDOR",))
        yield from self.steer((89.03, 41.75), 2.2)
        if self.f("player_z") < 41.3:
            # A surfacing jump can carry Max over the pool cover. If he
            # settles beside its edge, clear it with a separate jump.
            yield from self.hold(.12)
            yield from self.steer((89.03, 41.75), 1.40, jump=True)
            yield from self.steer((89.03, 41.75), 1.10)
        if self.f("player_z") < 41.3:
            raise ValueError("did not get past the original Endor pool cover")
        yield from self.steer((92.82, 41.75), 1.40)
        if self.f("player_x") < 92.3:
            yield from self.hold(.12)
            yield from self.steer((92.82, 41.75), 1.25, jump=True)
        yield from self.steer((92.82, 29.1), 4.50)
        yield from self.steer((92.82,28.27),.92,jump=True)
        yield from self.steer((89.02,28.27),1.6)
        self.checkpoint("climbed the dry Endor terrace")
        if self.f("player_y") < 3.85:
            raise ValueError("did not climb the original Endor terrace")
        self.phase="touch the original approach with the brass ring"
        yield from self.steer((89.01,30.45),1.20,jump=True)
        yield from self.wait_for(lambda:self.active("BULLRING"),6)
        self.checkpoint("consumed the brass ring at original moving approach")


    def grab_ring(self):
        self.phase = "ride the original approach to its south extent"
        yield from self.aim(math.pi)
        yield from self.wait_for(lambda: self.position("APPROACH","z") > 36.12, 15)
        self.checkpoint("approach near the south extent")
        yield from self.steer((89.04,36.92),.59)
        self.checkpoint("at the south edge of the moving platform")
        self.phase = "jump to the original bull ring"
        deadline = self.t + 1.48
        while self.t < deadline and self.row["locomotion"] != self.rope_locomotion:
            yield from self.steer((89.04,39.78),.026,jump=True,maximum=4.25)
        self.checkpoint("tried the original bull nose ring")
        if self.row["locomotion"] != self.rope_locomotion or self.active("BULLMASK"):
            raise ValueError("missed the original bull nose ring")
        self.phase = "hold the original bull ring as the exit rises"
        yield from self.wait_for(lambda: self.position("BULLDOOR","y") > 3.78, 9)
        self.checkpoint("the original bull door opened")


control = SpikesEndor().control


def verify_endor_trace(output, end_tick):
    verify_water_key_trace(output, end_tick)
    expected = ("DIVER", "UP", "GASP", "TANK", "UPTO", "ENDOR")
    path = 0
    aired = grabbed = checkpoint = False
    with (output / "campaign.csv").open(newline="") as file:
        for row in csv.DictReader(file):
            if int(row["tick"]) > end_tick:
                break
            if path < len(expected) and row["room"] == expected[path]:
                path += 1
            if row["room"] == "TANK" and row["locomotion"] == "3":
                aired |= float(row["air"]) > .98
            if path == len(expected) and row["room"] == "ENDOR":
                checkpoint |= row["checkpoint"] == "1"
                grabbed |= row["locomotion"] == "5" and float(row["player_z"]) > 38.4
    ranges = {"WATWHEEL": set(), "BULLDOOR": set(), "BULLRING": set(), "BULLMASK": set()}
    axes = {"WATWHEEL": "x", "BULLDOOR": "y", "BULLRING": "active", "BULLMASK": "active"}
    with (output / "entities.csv").open(newline="") as file:
        for row in csv.DictReader(file):
            if int(row["tick"]) > end_tick:
                break
            name = row["id"]
            if name in axes and row[axes[name]]:
                ranges[name].add(float(row[axes[name]]))
    wheel = ranges["WATWHEEL"]
    door = ranges["BULLDOOR"]
    if not (path == len(expected) and aired and grabbed and checkpoint
            and wheel and max(wheel) - min(wheel) > 2.75
            and door and max(door) - min(door) > 2.22
            and ranges["BULLRING"] == {0, 1} and ranges["BULLMASK"] == {0, 1}):
        raise ValueError("missing the original water wheel, bull ring, or door action")


def verify(output):
    end = json.loads((output / "report.json").read_text())
    if (end["level"] != "t2" or end["room"] != "ENDOR" or end["replay"] != "0"
            or end["locomotion"] != "5" or end["checkpoint"] != "1"):
        raise ValueError("did not activate the original Endor checkpoint and grab the bull ring")
    verify_endor_trace(output, int(end["tick"]))
