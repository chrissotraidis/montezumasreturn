"""Original Mac reference for the three lower-cave lifts and exit bumper."""

from fixtures.cat_caves_lower_cave import CatCavesLowerCave
from fixtures.cat_caves_turtle import CatCavesTurtle


class CatCavesNativeLower(CatCavesTurtle):
    lift_height = CatCavesLowerCave.lift_height
    returned = False

    def cross_curved_cave(self):
        yield from CatCavesLowerCave.cross_curved_cave(self)
        self.returned = True

    def control(self, frame):
        if self.returned:
            return None
        return super().control(frame)


control = CatCavesNativeLower().control
