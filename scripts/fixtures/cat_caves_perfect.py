"""Clear Cat Caves with all 88 treasures through ordinary controller input."""
from fixtures.cat_caves_high_coins import CatCavesHighCoins
from fixtures.cat_caves_john_wall import JohnWall
from fixtures.cat_caves_statue_wall import CatCavesStatueWall, ENTITY_NAMES
from fixtures.cat_caves_wind_pearls import CatCavesWindPearls


class CatCavesPerfect(JohnWall, CatCavesHighCoins):
    head = CatCavesStatueWall.head

    def cross_weapon_hall(self):
        yield from CatCavesWindPearls.cross_weapon_hall(self)
        yield from self.approach_pedestals()
        yield from self.air_point(126.6, 283.6, 1.3, jump_hold=.6)
        yield from self.hold(2)
        yield from self.open_john_wall()
        for x, z in ((129.7, 274.73), (125, 275.3), (122.68, 275.3)):
            yield from self.air_point(x, z, 2, jump_hold=0)
        yield from self.air_point(122.68, 277.67, 2, jump_hold=.52)
        yield from CatCavesStatueWall.statue_coins(self, range(84, 87), "pedestal coin", 18)
        self.checkpoint("collected all seven statue-room treasures")
        for x, z in ((126.5, 275.3), (125, 275.3), (120, 275.3), (117.2, 275.3),
                     (117.2, 279.3), (114.1, 281), (112.15, 281), (110, 281), (107.5, 278.1)):
            yield from self.air_point(x, z, 2, jump_hold=.52 if x == 126.5 else 0)

    def gate(self, threshold):
        yield from super().gate(threshold)
        if threshold > 352:
            # Face the last jaguar from inside the cage, clear of its raised lip.
            yield from self.air_point(245, 356.1, 2.2, jump_hold=0)


control = CatCavesPerfect().control
