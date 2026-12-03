"""Jump from the vertical maze rope to the west treasure pocket and back."""
from fixtures.lair_lift_pearls import ENTITY_FRAMES, ENTITY_NAMES, LairLiftPearls


class LairMazePearls(LairLiftPearls):
    def wait_for(self, predicate, seconds, *keys):
        yield from super().wait_for(predicate, seconds, *keys)
        if self.room == "ROPINTT" and seconds == 8 and keys == ("up",) and self.row["locomotion"] == "4":
            initial = int(self.row["treasure"])
            for _ in range(160):
                if self.f("player_y") > 46.5:
                    break
                yield ["up"]
            yield from self.hold(.095, "ctrl")
            yield from self.settle(-30.88, 148.56, 1.4)
            if int(self.row["treasure"]) != initial + 1:
                raise ValueError("missed the west maze gem")
            for tick in range(150):
                if self.row["locomotion"] == "4":
                    break
                controls = self.steer(-29.046, 150.42)
                if tick < 14:
                    controls.append("ctrl")
                yield controls
            else:
                raise ValueError("missed the vertical rope on the return from the pocket")
            for _ in range(180):
                if self.f("player_y") > 44.45:
                    break
                yield ["up"]


control = LairMazePearls().control
