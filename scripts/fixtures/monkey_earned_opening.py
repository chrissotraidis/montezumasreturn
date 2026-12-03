"""Finish Monkey Madness from the cartridge save earned after Dragonfly."""
from fixtures.monkey_live_finish import ENTITY_NAMES, MonkeyLiveFinish


TAYLOR_LIMITS = (1.0, .74, 2.1)


class MonkeyEarnedOpening(MonkeyLiveFinish):
    second_lift_delay = .032

    def play(self):
        if self.room != "INAPE" or abs(self.t - .48) > .00001:
            raise ValueError("expected the earned Monkey opening save at 0.48 seconds")
        yield from super().play()

    def fight_limits(self, name):
        if name == "TAYLOR":
            return TAYLOR_LIMITS
        return super().fight_limits(name)


control = MonkeyEarnedOpening().control
