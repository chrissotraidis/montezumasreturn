"""Clear Monkey after collecting the sixteen pearls above the top cannon deck."""
from fixtures.monkey_live_finish import MonkeyLiveFinish, ENTITY_NAMES
from fixtures.monkey_earned_opening import TAYLOR_LIMITS


class MonkeyFireRing(MonkeyLiveFinish):
    def leave_fire_decks(self):
        # Stay above the rotating deck and release jump between hops. The
        # pearls sit above standing reach around its four-unit orbit.
        end = self.t + 32
        while self.t < end:
            if self.f("player_y") < 5.5:
                raise ValueError("fell from the top FIRECATC deck")
            target = self.fire_deck(8, 4.0, .14)
            keys = list(next(self.drive(target, .02, maximum=3.7)))
            if self.t % .83 < .43:
                keys.append("ctrl")
            yield keys
        self.checkpoint("collected the top deck ring")
        yield from super().leave_fire_decks()

    def fight_limits(self, name):
        if name == "TAYLOR":
            return TAYLOR_LIMITS
        return super().fight_limits(name)


control = MonkeyFireRing().control
