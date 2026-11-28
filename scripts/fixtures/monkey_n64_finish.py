"""Collect both teeth, defeat Taylor and cross the ordinary Monkey finish."""

from fixtures.cat_caves import CatCaves
from fixtures.monkey_jaw import MonkeyJawRoute
from fixtures.monkey_n64_timed_door import ENTITY_NAMES as DOOR_NAMES, MonkeyTimedDoor

ENTITY_NAMES = DOOR_NAMES + ("LTOOTH", "RTOOTH", "TAYLOR", "UPJAW", "PILLDOOR")


class MonkeyFinish(MonkeyTimedDoor, MonkeyJawRoute):
    def fight_taylor(self):
        deadline = self.t + 30
        while self.frame.entities["TAYLOR"][0]["active"] != "1":
            if self.t > deadline:
                raise ValueError("Taylor did not wake on approach")
            boss = self.frame.entities["TAYLOR"][0]
            yield from self.drive((float(boss["x"]), float(boss["z"])), .035)
        yield from CatCaves.fight(self, "TAYLOR", self.f("score") + 5000, 125)

    def play(self):
        yield from super().play()
        yield from self.from_left_to_tooth()
        yield from self.return_to_jaw()
        yield from self.finish_monkey()
        self.phase = "falling across the authored Monkey exit"
        yield from self.wait_for(lambda: self.row["state"] == "4", 10)


control = MonkeyFinish().control
