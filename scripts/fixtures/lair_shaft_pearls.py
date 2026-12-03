"""Dive through the shaft pearls, sweep the submerged chamber and climb out."""
from fixtures.cat_caves_turtle import CatCavesTurtle
from fixtures.lair_opening_landings import ENTITY_FRAMES, ENTITY_NAMES, LairOpeningLandings
from fixtures.spikes_n64_beach import SpikesN64Beach


class LairShaftPearls(LairOpeningLandings):
    def descend_return_shaft(self):
        self.collect_shaft = True
        yield from super().descend_return_shaft()

    def go(self, x, z, seconds, tol=.26, jump=False, settle=.29):
        if getattr(self, "collect_shaft", False) and self.room == "STBHAL2T" and (x, z) == (-43.66, 35.26):
            self.collect_shaft = False
            before = self.f("treasure")
            for tx, duration, jump_hold in ((-49.9, 1.4, 0), (-48.7, .4, 0), (-44.93, 4.5, .45)):
                yield from CatCavesTurtle.air_point(self, tx, 33.52, duration, jump_hold=jump_hold)
            for tx, tz, duration in ((-47.51, 33.52, 5), (-42.31, 33.57, 5), (-44.93, 33.52, 2.2)):
                yield from SpikesN64Beach.swim_to(self, tx, -11.22, tz, duration)
            if self.f("treasure") != before + 10:
                raise ValueError("missed a shaft pearl")
            # Rise through the opening between the underwater chamber ceilings.
            for _ in range(800):
                if self.row["locomotion"] == "3":
                    break
                yield ["down", "ctrl"] if self.f("pitch") < 1.52 else ["ctrl"]
            yield from self.aim(3.14)
            for tick in range(145):
                yield ["up", "ctrl"] if tick % 40 < 20 else ["up"]
            yield from self.aim(1.57)
        yield from super().go(x, z, seconds, tol, jump, settle)

    def west_release(self):
        return (self.f("player_x") < -59.45 and self.f("player_y") > 27.00 and
                self.player_velocity("x") < -1.7 and self.player_velocity("y") > .8)


control = LairShaftPearls().control
