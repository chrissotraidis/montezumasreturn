"""Defeat Taylor and finish the original PLATTERX boss layout."""

import csv

from fixtures.guard_fight import punch_guard
from fixtures.temple_to_rope import TempleToRope
from fixtures.steering import steer_world


class MonkeyBoss(TempleToRope):
    drive = steer_world

    def play(self):
        self.phase = "dropping into Taylor's original arena"
        yield from self.wait_for(lambda: self.room == "TAYCRIBX", 10)
        yield from self.hold(.48)
        self.checkpoint("entered Taylor's original arena",("TAYCRIBX",))
        yield from self.drive((-69.4, 5.02), 2.1)
        self.phase = "fighting Taylor with ordinary attacks"
        yield from punch_guard(self, "TAYLOR", 125, gap=1.36, attacks=("space", "shift"))
        self.checkpoint("defeated Taylor")
        self.phase = "waiting for Taylor's original finish door"
        yield from self.wait_for(lambda: self.f("score") >= 5000, 9)
        yield from self.drive((-79.95, 5.1), 4.2)
        self.checkpoint("at the original finish door")
        yield from self.drive((-83.85, 5.1), 2.4, jump=True)
        self.phase = "dropping into the original finish"
        yield from self.wait_for(lambda: self.room == "GONERX" and self.f("player_y") < -64.75, 9)
        self.checkpoint("dropping into the original finish")

    def control(self, frame):
        if frame.campaign is None:
            return ()
        self.frame = frame
        if self.row["level"] != "platterx" or self.row["replay"] != "0":
            raise ValueError("expected the original alternate boss layout")
        if self.f("lives") == 0:
            raise ValueError("lost all lives in Taylor's original arena")
        return next(self.plan,None)


control = MonkeyBoss().control

def verify(output):
    with (output / "entities.csv").open(newline="") as file:
        defeated = any(row["id"] == "TAYLOR" and row["health"]
                       and float(row["health"]) <= 0 for row in csv.DictReader(file))
    if not defeated:
        raise ValueError("did not defeat the original Taylor")
    with (output / "campaign.csv").open(newline="") as file:
        if not any(row["room"] == "GONERX" and row["state"] == "4" and row["exit_flag"] == "1"
                   and row["campaign_enabled"] == "0" and row["replay"] == "0"
                   and int(row["score"]) >= 5000 for row in csv.DictReader(file)):
            raise ValueError("did not observe the original alternate-layout finish")
