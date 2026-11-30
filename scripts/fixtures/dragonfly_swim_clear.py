"""Earn all sixty Dragonfly treasures with the revised underwater turning."""
from fixtures.dragonfly_perfect_landings import DragonflyPerfectLandings, ENTITY_NAMES
from fixtures.temple_n64 import N64Temple


class DragonflySwimClear(DragonflyPerfectLandings):
    dome_jump_window = (.46, .62)
    swarm_gap = .85

    def cross_west_key_corridor(self):
        # Take the first banana before NICKPIT and save the others for the return.
        yield from self.steer((-51.75, -82.01), 1.36)
        yield from super().cross_west_key_corridor()

    def fight_pit_guard(self, name):
        yield from N64Temple.fight_guard(self, name, 95)


control = DragonflySwimClear().control
