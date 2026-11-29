"""Finish Monkey Madness from INAPE using the live 16 ms controller clock."""
import math

from fixtures.monkey_n64_arrow import MonkeyPortableGuards
from fixtures.monkey_n64_finish import ENTITY_NAMES, MonkeyFinish


class MonkeyLiveFinish(MonkeyFinish):
    second_lift_delay = .05

    def steer_water(self, x, z, *args, **kwargs):
        if self.room == "UPTRI" and (x, z) == (-17.46, 6.13):
            yield from self.hold(self.second_lift_delay)
            yield from MonkeyPortableGuards.steer_water(self, x, z, *args, **kwargs)
            return
        yield from super().steer_water(x, z, *args, **kwargs)

    def wait_for(self, predicate, seconds, *keys):
        if self.phase == "waiting for the original spearhead approach":
            yield from self.aim(-math.pi / 2)
            yield from super().wait_for(lambda: self.f("player_y") < -1.75, seconds)
        elif self.phase == "wait below the first original spinning deck":
            angle = 4.71
            target = (-35.299595 + 4.12 * math.sin(angle), 51.333881 + 4.12 * math.cos(angle))
            for keys in self.drive(target, 27, maximum=4.2):
                if predicate():
                    return
                yield keys
            raise ValueError("missed the first spinning deck")
        else:
            yield from super().wait_for(predicate, seconds, *keys)

    def drive(self, target, seconds, *args, **kwargs):
        if target == (23.95, 19.38):
            target = (23.60, 19.16)
        if target == (21.05, 19.12):
            yield from self.collect_spearhead()
        elif target not in ((23.61, 19.44), (24.18, 19.46)):
            yield from super().drive(target, seconds, *args, **kwargs)

    def collect_spearhead(self):
        for _ in range(220):
            x, y, _, _ = self.xyzh()
            vy = float(self.frame.entities["PLAYER"][0]["vy"])
            if -7.5 < y < -7.25 and abs(vy) < .20 and x < 21.48:
                break
            yield from super().drive((21.00, 19.13), .008, maximum=5.2)
        else:
            raise ValueError("missed the LONGPOKE floater")
        initial_score = self.f("score")
        for tick in range(110):
            target = (21.02, 19.14) if tick < 10 else (24.15, 19.41)
            yield from super().drive(target, .008, jump=tick < 63, maximum=5.3)
            vy = float(self.frame.entities["PLAYER"][0]["vy"])
            if self.f("score") > initial_score and self.f("player_x") > 23.5 and abs(vy) < 3:
                return
        raise ValueError("missed the return lift after the spearhead")


control = MonkeyLiveFinish().control
