"""Complete the original Cat Caves route by ordinary keyboard input."""

import csv
import math

from fixtures.cat_caves_boss import CatCavesBoss
from fixtures.cat_caves_checkpoint import CatCavesCheckpoint, verify_checkpoint_trace
from fixtures.temple_boss import TempleBoss
from audit_profile import inspect, read_profile
from verify_native_profile import PLAYER


class CatCavesComplete(CatCavesCheckpoint):
    def play(self):
        yield from super().play()
        yield from self.fight_boss()

    gate = CatCavesBoss.gate
    enter_arena = CatCavesBoss.enter_arena
    fight_jaguars = CatCavesBoss.fight_jaguars
    take_exit = CatCavesBoss.take_exit

    def fight(self, name, points, seconds=32, *, reentry=None):
        if reentry is None:
            yield from super().fight(name, points, seconds)
        else:
            yield from TempleBoss.fight(self, name, points, reentry=reentry)

    def reenter(self, enemy):
        # A normal respawn initializes Max and his camera in the same
        # direction. Reset here even if a score award added a life earlier.
        self.heading_offset = 0
        yield from CatCavesBoss.reenter(self, enemy)

    heading_offset = 0

    def f(self, key):
        value = super().f(key)
        if key == "yaw" and self.heading_offset:
            return math.remainder(value + self.heading_offset, math.tau)
        return value

    def fight_boss(self):
        yield from self.air_point(247.23, 332.01, duration=.76, jump_hold=0, heading=math.pi / 2)
        yield from self.air_point(247.23, 334.17, duration=1.07, jump_hold=.32, heading=math.pi / 2)
        yield from self.hold(.28)
        self.checkpoint("Cat Caves checkpoint fruit")
        start_x = self.f("player_x")
        yield from self.hold(.16, "up")
        if self.f("player_x") > start_x + .025 and self.f("yaw") < 0:
            self.heading_offset = math.pi
        yield from self.hold(.16)
        self.checkpoint("verified physical heading at the checkpoint")
        self.may_respawn = True
        yield from self.enter_arena()
        yield from self.fight_jaguars()
        yield from self.take_exit()


control = CatCavesComplete().control


def verify(output):
    awards = set()
    start = checkpoint = finish = None
    previous_score = None
    with (output / "campaign.csv").open(newline="") as file:
        for row in csv.DictReader(file):
            if row["level"] != "rec" or row["replay"] != "0":
                continue
            if start is None:
                start = row
            if row["room"] == "Z" and checkpoint is None:
                checkpoint = row
            score = int(row["score"])
            if row["room"] == "NEWJAG" and previous_score is not None and score - previous_score == 5000:
                awards.add(score)
            previous_score = score
            if row["room"] == "ENDIT" and row["exit_flag"] == "1" and row["state"] == "4":
                finish = row
                break
    if (not start or start["room"] != "SEEYA" or start["checkpoint"] != "0"
            or not checkpoint or not finish or len(awards) != 3
            or int(finish["score"]) < int(checkpoint["score"]) + 15000):
        raise ValueError("missing the normal Cat Caves opening, three Jaguar awards, or original exit")
    verify_checkpoint_trace(output, int(checkpoint["tick"]))

    if finish["campaign_enabled"] == "1":
        before = inspect(read_profile(output / "before.plr"))
        saved = inspect(read_profile(output / "profile" / PLAYER))
        stage = saved["stages"][1]
        if (before["highest_unlocked_stage_index"] != 1
                or saved["highest_unlocked_stage_index"] != 2
                or finish["campaign_index"] != "1" or finish["checkpoint"] != "1"
                or stage["best_score"] < int(finish["score"])
                or not stage["boss_start"]["available"]):
            raise ValueError("the earned Cat Caves checkpoint and Lair unlock were not saved")
