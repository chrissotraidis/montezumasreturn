"""Use the two upper UPHEAD lifts to reach the suspended pearls."""
from fixtures.monkey_firstup_pearls import ENTITY_NAMES, MonkeyFirstUpPearls


class MonkeyUpheadPearls(MonkeyFirstUpPearls):
    def drive(self, target, seconds, **options):
        if target == (11.71, 44.48):
            yield from super().drive((10.91, 45.17), .74)
            deadline = self.t + 18
            while self.t < deadline and self.f("player_y") < 9.75:
                yield from super().drive((10.91, 45.17), .08)
            yield from super().drive((10.91, 45.17), .65, jump=True)
        if target == (11.18, 40.65):
            deadline = self.t + 18
            while self.t < deadline:
                x, _ = self.high_lift()
                yield from super().drive((x + .38, 40.77), .08)
                if self.f("player_y") > 13.85 and self.f("player_x") > 14.25:
                    break
            yield from super().drive((14.93, 40.77), .52, jump=True)
            yield from super().drive(lambda: (self.high_lift()[0] - .47, 40.68), .8)
            yield from self.wait_for(lambda: self.f("player_y") > 13.64, 16)
        yield from super().drive(target, seconds, **options)


control = MonkeyUpheadPearls().control
