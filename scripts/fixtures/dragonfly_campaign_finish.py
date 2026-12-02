"""Finish the earned Dragonfly campaign stage with ordinary game inputs."""

import csv
from pathlib import Path

from fixtures.dragonfly_campaign_east import DragonflyCampaignEast
from fixtures.dragonfly_east_return import DragonflyEastReturnRoute
from fixtures.dragonfly_fan import DragonflyFanRoute
from fixtures.guard_fight import punch_guard


class DragonflyCampaignFinish(DragonflyFanRoute, DragonflyEastReturnRoute, DragonflyCampaignEast):
    def fight_statues(self):
        self.phase = "fighting the first original STATUES guard"
        straight = getattr(self, "straight_strikes", False)
        yield from punch_guard(self, "NICKDY1", 75, gap=1.16, straight=straight)
        self.checkpoint("first original STATUES guard defeated")
        self.phase = "fighting the second original STATUES guard"
        for keys in punch_guard(self, "NICKDY2", 65, gap=.98, straight=straight):
            if any(row["health"] and float(row["health"]) <= 0
                   for row in self.frame.entities.get("NICKDY2", ())):
                break
            yield keys
        self.checkpoint("second original STATUES guard defeated")

    def play(self):
        yield from super().play()
        yield from self.reach_statues()
        yield from self.take_east_key()
        yield from self.fight_statues()
        yield from self.leave_statues()
        yield from self.return_east_to_tsquare()
        yield from self.finish_dragonfly()


control = DragonflyCampaignFinish().control


def verify(output: Path):
    with (output / "campaign.csv").open(newline="") as file:
        if not any(row["level"] == "water" and row["room"] == "WATEND"
                   and row["campaign_index"] == "3" and row["campaign_enabled"] == "1"
                   and row["level_mode"] == "0" and row["replay"] == "0"
                   and row["state"] == "4" and row["exit_flag"] == "1"
                   for row in csv.DictReader(file)):
            raise ValueError("did not observe the earned original Dragonfly finish")
