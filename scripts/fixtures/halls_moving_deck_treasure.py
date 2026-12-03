"""Jump for the pearls above the CONMAN conveyors and GEER decks."""
from fixtures.halls_chute_treasure import (
    ENTITY_FRAMES, ENTITY_NAMES, NATIVE_MATRIX_ORDER, HallsChuteTreasure,
)


class HallsMovingDeckTreasure(HallsChuteTreasure):
    def board_conveyor(self, index, offset, horizon):
        yield from super().board_conveyor(index, offset, horizon)
        pearl_z = -239.14264 - 6 * index
        deadline = self.t + 9
        while self.t < deadline:
            z = float(self.conveyors()[index]["z"])
            if abs(z - pearl_z) < .85:
                break
            yield from self.steer((-5.71, z), .016, maximum=4.3)
        for tick in range(66):
            z = pearl_z if tick < 28 else float(self.conveyors()[index]["z"])
            yield from self.steer((-5.71, z), .008, jump=tick < 26, maximum=4.5)

    def gear_jump(self, index, offset, horizon):
        yield from super().gear_jump(index, offset, horizon)
        if not any(e["home_room"] == "GEER" for e in self.frame.entities.get("TREASURE", ())):
            return
        pivot = self.GEER_PIVOTS[index]
        deadline = self.t + 10
        while self.t < deadline:
            y, z = self.geer_decks()[index]
            if abs(z - pivot) < 1.65 and self.geer_decks(.16)[index][0] > y:
                break
            yield from self.steer((-11.91, z), .016, maximum=5.3)
        for tick in range(80):
            _, z = self.geer_decks()[index]
            yield from self.steer((-11.91, pivot if tick < 31 else z), .008, jump=tick < 30, maximum=5.3)


control = HallsMovingDeckTreasure().control
