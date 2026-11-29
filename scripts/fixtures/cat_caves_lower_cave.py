"""Collect the three lower-cave coins and ride the lifts back to the key route."""

from fixtures.cat_caves_statue_room import CatCavesStatueRoom, ENTITY_NAMES


class CatCavesLowerCave(CatCavesStatueRoom):
    def approach_pedestals(self):
        for x, z in ((110.4, 281.02), (111.95, 281.02), (113.4, 281.02), (117.2, 279.3),
                     (117.2, 275.3), (122.68, 275.3), (122.68, 277.67), (126.74, 277.74), (126.67, 280.71)):
            yield from self.air_point(x, z, duration=2.0, jump_hold=.52 if z in (277.67, 277.74, 280.71) else 0)

    def lift_height(self, x):
        return next(float(row["y"]) for row in self.frame.entities.get("", ())
                    if row["home_room"] == "LOWCAVEZ" and abs(float(row["x"]) - x) < .02)

    def cross_curved_cave(self):
        yield from self.point(57.55, 254.30, tol=.23)
        yield from self.point(55.60, 256.15, tol=.21)
        yield from self.point(54.65, 258.45, tol=.23)
        initial = int(self.row["treasure"])
        for x, z in ((59.9, 258.9), (59.9, 258.9), (60.68, 253.62), (58.24, 255.36),
                     (56.28, 256.60), (55.5, 260.8), (56.85, 262.0)):
            yield from self.air_point(x, z, duration=3, jump_hold=0)
        self.checkpoint("collected the lower cave coins", ("LOWCAVEZ",))
        if int(self.row["treasure"]) != initial + 3:
            raise ValueError("missed a lower-cave coin")

        # Board from beside the descending low lift. Each transfer is possible
        # as the occupied platform rises and the next platform approaches it.
        yield from self.wait_for(lambda: self.lift_height(58.74) < 5.68, 9)
        yield from self.air_point(58.74, 262.85, duration=1.2, jump_hold=.50)
        for deck, height, x, z in ((58.74, 8.96, 55.38, 259.66), (55.38, 12.85, 57.68, 255.71)):
            yield from self.wait_for(lambda: self.lift_height(deck) > height, 8)
            yield from self.air_point(x, z, duration=1.3, jump_hold=.55)
        yield from self.wait_for(lambda: self.lift_height(57.68) > 16.65, 8)
        yield from self.air_point(59.12, 257.2, duration=1.25, jump_hold=.55)
        for x, z in ((57.9, 259.1), (58.7, 260.65), (60.2, 260.85), (61.9, 261.11)):
            yield from self.air_point(x, z, duration=1.7, jump_hold=0)
        yield from self.air_point(59.6, 263.55, duration=3.4, jump_hold=0)
        self.checkpoint("returned from the lower cave bumper", ("CURVCAVZ",))
        yield from self.point(62.2, 264.57, tol=.22)


control = CatCavesLowerCave().control
