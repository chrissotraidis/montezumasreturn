"""Earn the first Monkey Madness tooth from normal cartridge-stage entry."""

from fixtures.cat_caves import CatCaves
from fixtures.monkey_first_tooth import MonkeyFirstTooth
from fixtures.monkey_n64_toothbar import MonkeyTowerTransfer

ENTITY_NAMES = ("TARB", "TLIZ1", "TLIZ2")


class MonkeyPortableFirstTooth(MonkeyTowerTransfer, MonkeyFirstTooth):
    def fight_tooth_guard(self, name):
        if name == "TLIZ2":
            # Approach around the low gate to give the second guard a clear path.
            yield from self.drive((-9, 49), 3.5)
            yield from self.drive((0, 49), 4.0)
        deadline = self.t + 30
        while self.frame.entities[name][0]["active"] != "1":
            if self.t > deadline:
                raise ValueError(f"{name} did not wake on approach")
            guard = self.frame.entities[name][0]
            yield from self.drive((float(guard["x"]), float(guard["z"])), .035)

        def defeated():
            rows = self.frame.entities.get(name, ())
            return not rows or float(rows[0]["health"]) <= 0 or rows[0]["enabled"] == "0"

        yield from CatCaves.fight_until(self, name, defeated, 105)


control = MonkeyPortableFirstTooth().control
