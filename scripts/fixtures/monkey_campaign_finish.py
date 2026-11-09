"""Play Monkey Madness from its original campaign start to the finish shaft."""

import csv

from audit_profile import inspect, read_profile
from fixtures.monkey_cannon import MonkeyCannonRoute
from fixtures.monkey_jaw import MonkeyJawRoute
from fixtures.monkey_return_lava import MonkeyApeKey
from fixtures.monkey_second_tooth import MonkeySecondToothRoute
from verify_native_profile import PLAYER


class MonkeyCampaignFinish(MonkeyJawRoute, MonkeySecondToothRoute, MonkeyCannonRoute, MonkeyApeKey):
    def play(self):
        yield from super().play()
        yield from self.reach_tooth_room()
        yield from self.take_second_tooth()
        yield from self.return_to_jaw()
        yield from self.finish_monkey()


control = MonkeyCampaignFinish().control


def verify(output):
    with (output / "campaign.csv").open(newline="") as file:
        finish = next((row for row in csv.DictReader(file)
                       if row["level"] == "platter" and row["room"] == "GONER"
                       and row["campaign_enabled"] == "1" and row["campaign_index"] == "4"
                       and row["level_mode"] == "0" and row["replay"] == "0"
                       and row["state"] == "4" and row["exit_flag"] == "1"), None)
    if finish is None:
        raise ValueError("did not observe the earned original Monkey Madness finish")

    with (output / "entities.csv").open(newline="") as file:
        if not any(row["id"] == "TAYLOR" and row["home_room"] == "TAYCRIB"
                   and row["health"] and float(row["health"]) <= 0 for row in csv.DictReader(file)):
            raise ValueError("missing the original Taylor defeat")

    before = inspect(read_profile(output / "before.plr"))
    saved = inspect(read_profile(output / "profile" / PLAYER))
    if (before["highest_unlocked_stage_index"] != 4 or saved["highest_unlocked_stage_index"] != 5
            or saved["stages"][4]["best_score"] < int(finish["score"])):
        raise ValueError("the original Monkey Madness result and next unlock were not saved")
