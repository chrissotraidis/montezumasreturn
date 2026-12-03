"""Complete the original normal Lair route by ordinary keyboard input."""

import csv
import math

from audit_profile import inspect, read_profile
from fixtures.lair_boss import LairBoss
from fixtures.lair_upper import LairUpper
from verify_native_profile import PLAYER


class LairComplete(LairUpper):
    mine = LairBoss.mine
    fight_hot = LairBoss.fight_hot

    def play(self):
        yield from super().play()
        yield from self.take_rising_rope()
        yield from self.launch_to_surface()
        yield from self.aim(math.pi)
        yield from self.fight_hot()
        yield from LairBoss.descend_to_exit(self, "UNDONE")

    def exit_rope_release(self):
        return (self.f("player_x") < -60.92 and self.player_velocity("x") < -1.3 and
                self.player_velocity("y") > .7)

    def take_rising_rope(self):
        self.phase = "approaching the takeoff point on the fourth conveyor"
        end = self.t + 4.5
        while self.t < end and self.f("player_x") >= -59.0:
            yield self.steer(-59.7, 111.51)
        self.checkpoint("at the rising exit rope", ("CONNIE",))
        if self.f("player_x") >= -59 or self.f("player_y") < 37.9:
            raise ValueError("did not reach the last conveyor's takeoff point")

        self.phase = "catching the original conveyor exit rope"
        end = self.t + 1.55
        while self.t < end and self.row["locomotion"] != "5":
            yield ["ctrl", *self.steer(-60.8, 111.42)]
        if self.row["locomotion"] != "5":
            raise ValueError("missed the original conveyor exit rope")
        self.checkpoint("caught the rising exit rope", ("CONNIE",))

        self.phase = "waiting for the exit rope to reach its upper stop"
        yield from self.wait_for(lambda: float(self.room_entity("REPE", "CONNIE")["y"]) > 44.98, 6, "up")
        yield from self.leave_conveyor_rope()
        yield from self.settle(-65.62, 111.48, 2.2)
        self.checkpoint("landed on the upper CONNIE exit shelf", ("CONNIE",))
        if self.f("player_y") < 41.42:
            raise ValueError("missed the upper CONNIE exit shelf")

    def leave_conveyor_rope(self):
        self.phase = "swinging west toward the upper CONNIE ledge"
        yield from self.wait_for(self.exit_rope_release, 6, "up")
        yield from self.hold(.095, "up", "ctrl")

    def launch_to_surface(self):
        self.phase = "stepping onto the original surface launch pad"
        end = self.t + 3
        while self.t < end and self.player_velocity("y") < 12:
            yield self.steer(-68.52, 111.52)
        if self.player_velocity("y") < 12:
            raise ValueError("missed the original surface launch pad")
        self.checkpoint("launched through the CONNIE ceiling", ("CONNIE", "SURFACET"))

        self.phase = "following the high portal to the boss hall"
        end = self.t + 4
        while self.t < end and not (self.room == "SURFACET" and self.f("player_y") > 55.7):
            yield self.steer(-68.43, 111.52)
        yield from self.settle(-68.43, 119.25, 2.65)
        self.checkpoint("reached the original HOT fight hall", ("SURFACET", "HBOSS"))
        if self.f("player_y") < 55.3:
            raise ValueError("missed the original surface landing")


def verify(output):
    opening = surface = defeated = finish = None
    previous_score = None
    with (output / "campaign.csv").open(newline="") as source:
        for row in csv.DictReader(source):
            if row["level"] != "un" or row["replay"] != "0" or row["level_mode"] != "0":
                continue
            score = int(row["score"])
            opening = opening or row
            if row["room"] == "SURFACET" and surface is None:
                surface = row
            if row["room"] == "HBOSS" and previous_score is not None and score - previous_score == 5000:
                defeated = row
            if row["room"] == "UNDONE" and row["state"] == "4" and row["exit_flag"] == "1":
                finish = row
                break
            previous_score = score
    if (not opening or opening["room"] != "ASTARTT" or not surface or not defeated or not finish or
            int(finish["lives"]) < int(opening["lives"])):
        raise ValueError("missing the normal Lair opening, Lavalord award, or original exit")

    if finish["campaign_enabled"] == "1":
        before = inspect(read_profile(output / "before.plr"))
        saved = inspect(read_profile(output / "profile" / PLAYER))
        stage = saved["stages"][2]
        if (before["highest_unlocked_stage_index"] != 2 or saved["highest_unlocked_stage_index"] != 3 or
                finish["campaign_index"] != "2" or stage["best_score"] < int(finish["score"]) or
                stage["best_time_raw"] <= 0 or not stage["boss_start"]["available"]):
            raise ValueError("the Lair result, Boss Start, and Dragonfly unlock were not saved")


control = LairComplete().control
