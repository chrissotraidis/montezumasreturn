"""Sweep the wind-key shelf after collecting the nine flooded pipe pearls."""

from fixtures.cat_caves_pipe_pearls import CatCavesPipePearls, ENTITY_NAMES


class CatCavesKeyShelf(CatCavesPipePearls):
    def leave_key_shelf(self):
        # Hop to each outer edge of the shelf, then line up for the upper rope.
        for x in (89.33, 85.85, 87.72):
            yield from self.air_point(x, 345.8, duration=1.23, jump_hold=.46)
        yield from super().leave_key_shelf()

    def take_exit(self):
        # The Jaguars can leave Max west of the door. Center him before the lip.
        yield from self.go(247.23, 360.5, 7, .19)
        yield from super().take_exit()


control = CatCavesKeyShelf().control
