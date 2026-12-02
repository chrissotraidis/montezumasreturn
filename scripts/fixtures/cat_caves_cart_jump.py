"""Probe: jump at the CHURLZ ramp lip to follow the pearl arc further."""

import os

from fixtures.cat_caves_bunch_coins import CatCavesBunchCoins, ENTITY_NAMES


class CatCavesCartJump(CatCavesBunchCoins):
    def churlz_left(self):
        return sorted(int(e["object"]) for e in self.frame.entities.get("TREASURE", ())
                      if e["home_room"] == "CHURLZ")

    def ride_south(self, jump_z):
        yield from self.point(91.7, 356.34, tol=.23)
        yield from self.point(102.70, 356.44, tol=.24)
        yield from self.aim(0)
        yield from self.point(102.73, 353.02, tol=.24)
        wait = float(os.environ.get("MR64_CART_WAIT", "2.8"))
        if wait > 0:
            yield from self.hold(wait)
        start = self.t
        jumped = False
        peak = 0
        while self.t < start + 3 + 2.8 - wait:
            keys = ["up"]
            if jumped and self.t > self.jump_until and os.environ.get("MR64_CART_STEER"):
                tz = float(os.environ["MR64_CART_STEER"])
                keys = next(iter(self.air_point(102.73, tz, duration=.02, jump_hold=0)), ["up"])
            if not jumped and self.f("player_z") < jump_z:
                jumped = True
                self.jump_until = self.t + float(os.environ.get("MR64_CART_HOLD", ".5"))
            if jumped and self.t < self.jump_until:
                keys.append("ctrl")
            peak = max(peak, self.f("player_y"))
            z = self.f("player_z")
            for target in (318.04, 312.34):
                if abs(z - target) < .3:
                    self.checkpoint(f"at z {z:.2f}: y {self.f('player_y'):.2f} x {self.f('player_x'):.2f}")
            yield keys
        self.checkpoint(f"south ride jump at z<{jump_z}: peak {peak:.2f}, CHURLZ left {self.churlz_left()}")

    def cross_cart(self):
        yield from super().cross_cart()
        for jump_z in [float(v) for v in os.environ.get("MR64_CART_JUMPS", "338,337,336").split(",")]:
            # Walk back north along the floor to the start of the south ride.
            yield from self.point(102.58, 310.27, tol=.23)
            yield from self.point(93.66, 310.27, tol=.23)
            yield from self.aim(3.14159)
            yield from self.point(93.66, 313.67, tol=.23)
            yield from self.hold(2.8)
            yield from self.hold(3, "up")
            yield from self.ride_south(jump_z)


control = CatCavesCartJump().control

