"""Resume the original Lair-to-Dragonfly cartridge save and clear normal WATER."""
from fixtures.dragonfly_live_finish import DragonflyLiveFinish, ENTITY_NAMES
from fixtures.dragonfly_perfect_landings import DragonflySafeLandings


class DragonflyEarnedOpening(DragonflySafeLandings, DragonflyLiveFinish):
    def opening_drop(self):
        if self.room != "WENTER" or abs(self.t - .48) > .00001:
            raise ValueError("expected the earned Dragonfly opening save at 0.48 seconds")
        # The saved player has already turned during the fall. Face the drain
        # before taking the lower pearl path into the water.
        yield from self.aim(0)
        yield from self.wait_for(lambda: self.room == "HICHAIR" and self.row["locomotion"] == "2", 12)
        yield from self.hold(1)


control = DragonflyEarnedOpening().control
