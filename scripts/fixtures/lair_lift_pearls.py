"""Jump with the rising SPIRBRIT lift to reach the entire overhead column."""
from fixtures.lair_conveyor_pearls import ENTITY_FRAMES, ENTITY_NAMES, LairConveyorPearls


class LairLiftPearls(LairConveyorPearls):
    def exact(self, x, z, seconds):
        if self.room == "SPIRBRIT" and (x, z, seconds) == (-.55, -13.14, 2.7):
            initial = int(self.row["treasure"])
            yield from self.hold(.75, "ctrl")
            yield from self.hold(2.6)
            if int(self.row["treasure"]) != initial + 6:
                raise ValueError("missed part of the lift column")
        yield from super().exact(x, z, seconds)


control = LairLiftPearls().control
