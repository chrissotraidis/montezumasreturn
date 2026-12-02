"""Finish normal Dragonfly with all treasures and the first-person moves enabled."""
from fixtures.dragonfly_perfect_landings import DragonflyPerfectLandings, ENTITY_NAMES
from fixtures.dragonfly_gun import DragonflyGunRoute
from fixtures.temple_n64 import N64Temple


class DragonflyOpeningPerfect(DragonflyPerfectLandings):
    def move_gun_block(self):
        yield from N64Temple.fight_guard(self, "GNICK", 45)
        yield from DragonflyGunRoute.move_gun_block(self)

    def jump_from_circa_spike(self, index, dest, amount):
        if index == 5:
            # Let the spike rise farther before jumping across to SPIKE4.
            amount += .45
        if index == 4:
            pad = self.circa_spike(index)
            yield from self.steer((float(pad["x"]), float(pad["z"])), .9, maximum=2)
        yield from super().jump_from_circa_spike(index, dest, amount)


control = DragonflyOpeningPerfect().control
