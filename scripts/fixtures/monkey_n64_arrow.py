"""Reach LOWUPTRI with the earned arrow from Monkey Madness's normal entry."""

from fixtures.cat_caves import CatCaves
from fixtures.monkey_glasses_west import MonkeyGlassesWest
from fixtures.steering import steer_world


class MonkeyPortableGuards:
    drive = steer_world
    enemy = CatCaves.enemy

    def fight_limits(self, name):
        return 1.8, 1.45, 2.1

    def go(self, x, z, *args, **kwargs):
        if self.room == "APEFACE" and (x, z) == (-27.67, 23.75):
            yield from CatCaves.fight(self, "ACHUCK", self.f("score") + 1, 45)
            yield from self.drive((-28.05, 15.02), 3)
            yield from self.aim(-1.57)
        yield from super().go(x, z, *args, **kwargs)

    def steer_water(self, x, z, *args, **kwargs):
        # Make room to fight on the east shore before crossing to the Hub lift.
        if self.room == "HUBEAST" and (x, z) == (16.23, 28.46):
            yield from CatCaves.fight(self, "HCHUCK", self.f("score") + 1, 60)
            yield from self.drive((15.54, 25.69), 3)
            yield from self.aim(-.012)
        yield from super().steer_water(x, z, *args, **kwargs)


class MonkeyArrow(MonkeyPortableGuards, MonkeyGlassesWest):
    pass


control = MonkeyArrow().control
