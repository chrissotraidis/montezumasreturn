"""Clear Cat with the CHURLZ end coins and the high STALFALZ coin."""
import math

from fixtures.cat_caves_bunch_coins import CatCavesBunchCoins, ENTITY_NAMES


class CatCavesHighCoins(CatCavesBunchCoins):
    def cross_stalactite_floor(self):
        yield from super().cross_stalactite_floor()
        yield from self.climb_lowered_steps(last="stalactite 3")
        # Run from the back of the third step toward the coin before takeoff.
        yield from self.air_point(87.5, 248.9, duration=1.25, jump_hold=0)
        yield from self.aim(math.atan2(88.56 - 87.5, 248.9 - 255.19))
        yield from self.hold(.56, "up")
        yield from self.hold(.65, "up", "ctrl")
        yield from self.air_point(88.56, 255.19, duration=.85, jump_hold=0)
        self.checkpoint("ran off the third stalactite toward coin 14")
        yield from self.point(91.78, 255.3)

    def rail_jump(self, takeoff_z, direction, hold):
        deadline = self.t + 6.1
        jump_at = None
        while self.t < deadline:
            distance = (takeoff_z - self.f("player_z")) * direction
            if jump_at is None and distance <= 0:
                jump_at = self.t
            keys = ["up"] if distance <= 1.5 or jump_at is not None else []
            if jump_at is not None and self.t - jump_at < hold:
                keys.append("ctrl")
            yield keys

    def cross_cart(self):
        yield from super().cross_cart()
        yield from self.point(102.58, 310.27, tol=.23)
        yield from self.point(93.66, 310.27, tol=.23)
        yield from self.aim(math.pi)
        yield from self.point(93.66, 313.67, tol=.23)
        yield from self.rail_jump(328.15, 1, .12)
        yield from self.point(91.7, 356.34, tol=.23)
        yield from self.point(102.70, 356.44, tol=.24)
        yield from self.aim(0)
        yield from self.point(102.73, 353.02, tol=.24)
        yield from self.rail_jump(335.85, -1, .32)
        self.checkpoint("rode both carts for the end coins")


control = CatCavesHighCoins().control
