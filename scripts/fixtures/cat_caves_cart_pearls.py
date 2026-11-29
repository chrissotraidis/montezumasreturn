"""Sweep the two opposing CHURLZ cart launches after the turtle and pipe rings."""

import math

from fixtures.cat_caves_turtle_pearls import CatCavesTurtlePearls, ENTITY_NAMES


class CatCavesCartPearls(CatCavesTurtlePearls):
    def cross_cart(self):
        yield from super().cross_cart()
        for _ in range(2):
            yield from self.point(102.58, 310.27, tol=.23)
            yield from self.point(93.66, 310.27, tol=.23)
            yield from self.aim(math.pi)
            yield from self.point(93.66, 313.67, tol=.23)
            yield from self.hold(2.8)
            yield from self.hold(3, "up")
            yield from super().cross_cart()


control = CatCavesCartPearls().control
