"""Defeat the original Dragonfly swarm and leave the WATERX boss layout."""

import csv

from fixtures.guard_fight import punch_guard
from fixtures.temple_to_rope import TempleToRope

SMALL = tuple(f"LMIKE{i}" for i in range(6))
FIGHT_ORDER = ("BIGMIKE", "MMIKE0", *SMALL[:3], "MMIKE1", *SMALL[3:])


class DragonflyBoss(TempleToRope):
    def play(self):
        self.phase = "dropping into the original Dragonfly boss arena"
        yield from self.wait_for(lambda: self.room == "BMIKESX" and self.f("player_y") < 9, 7)
        self.checkpoint("entered the original Dragonfly boss arena")
        yield from self.defeat_swarm("WATENDX")

    def defeat_swarm(self, exit_room):
        yield from self.go(-21.0, -47.8, 4, .25)
        for enemy in FIGHT_ORDER:
            self.phase = f"fighting {enemy}"
            if enemy in SMALL:
                yield from punch_guard(self, enemy, 68, gap=.75, attacks=("space", "shift"),
                                       straight=getattr(self, "straight_strikes", False))
                self.checkpoint(f"ended the pursuit of {enemy}")
            else:
                yield from self.fight(enemy, 100)
                self.checkpoint(f"defeated {enemy}")
        self.phase = "waiting for the original arena door"
        yield from self.wait_for(lambda: float(self.frame.entities["WEXIT"][0]["y"]) > 11.8, 10)
        self.checkpoint("all six enemies opened the original arena door")
        yield from self.aim(0)
        yield from self.approach_boss_door()
        yield from self.hold(.16)
        yield from self.hold(1.12, "up", "ctrl")
        self.checkpoint("jumped through the original raised exit", (exit_room,))
        self.phase = "dropping into the original finish"
        yield from self.wait_for(lambda: self.room == exit_room and self.f("player_y") < -8.5, 8)
        self.checkpoint("dropping into the original finish")

    def approach_boss_door(self):
        yield from self.go(-21.04, -61.20, 6, .21)

    def control(self, frame):
        if not frame.campaign:
            return ()
        self.frame = frame
        if self.row["level"] != "waterx" or self.row["replay"] != "0":
            raise ValueError("expected the original WATERX layout")
        if self.f("lives") == 0:
            raise ValueError("ran out of lives")
        return next(self.plan, None)


control = DragonflyBoss().control


def verify(output):
    defeated = set()
    door_heights = set()
    with (output / "entities.csv").open(newline="") as file:
        for row in csv.DictReader(file):
            if row["home_room"] != "BMIKESX":
                continue
            name = row["id"]
            if name in FIGHT_ORDER and row["health"] and float(row["health"]) <= 0:
                defeated.add(name)
            if name == "WEXIT" and row["y"]:
                door_heights.add(float(row["y"]))
    if defeated != set(FIGHT_ORDER) or not door_heights or max(door_heights) - min(door_heights) < 3.49:
        raise ValueError("expected all nine original enemies to fall and the original door to rise")
    with (output / "campaign.csv").open(newline="") as file:
        if not any(row["room"] == "WATENDX" and row["state"] == "4" and row["exit_flag"] == "1"
                   and row["campaign_enabled"] == "0" and row["replay"] == "0"
                   for row in csv.DictReader(file)):
            raise ValueError("did not observe the original alternate-layout finish")
