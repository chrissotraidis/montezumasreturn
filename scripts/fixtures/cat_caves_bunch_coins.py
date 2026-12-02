"""Collect the three remaining BUNCHALZ coins on top of the lower-cave route.

Two coins hang mid-shaft at y 26.37, 2.5-2.7 units from the lower rope; Max
climbs, faces each coin, lets go and lands on the shaft floor. The third sits
on the key shelf at x 85.85, 2.5 units west of the key.
"""

import math

from fixtures.cat_caves_lower_cave import CatCavesLowerCave, ENTITY_NAMES as BASE_NAMES

ENTITY_NAMES = BASE_NAMES + ("DWT",)

ROPE = (87.47, 347.72)
LOWER_COINS = ((85.85, 345.77), (89.33, 345.77))
SHELF_COIN = (85.85, 345.77)


class CatCavesBunchCoins(CatCavesLowerCave):
    rope_release_y = 27.4

    def grab_lower_rope(self):
        yield from self.point(85.77, 349.36, tol=.22)
        yield from self.point(86.78, 347.72, tol=.19)
        yield from self.aim(math.pi / 2)
        yield from self.hold(.31, "ctrl")
        yield from self.wait_for(lambda: self.row["locomotion"] == "4", 2.3, "up")

    def lower_coin(self, coin, regrab=True):
        before = int(self.row["treasure"])
        if self.row["locomotion"] != "4":
            yield from self.grab_lower_rope()
        self.phase = "climb lower rope toward a mid-shaft coin"
        yield from self.wait_for(lambda: self.f("player_y") > self.rope_release_y, 9, "up")
        yield from self.aim_rope(math.atan2(coin[0] - ROPE[0], -(coin[1] - ROPE[1])))
        yield from self.hold(.095, "ctrl")
        yield from self.wait_for(lambda: self.row["locomotion"] != "4", .7)
        gap = 9.0
        start = self.t
        # Out to the coin, then back to the rope before reaching the floor and
        # the Tony (ID DWT) that guards it.
        while self.t < start + 1.0 and int(self.row["treasure"]) <= before:
            x, y, z, _ = self.xyzh()
            gap = min(gap, math.dist((x, y, z), (coin[0], 26.37, coin[1])))
            yield from self.air_point(coin[0], coin[1], duration=.025, jump_hold=0)
        got = int(self.row["treasure"]) > before
        while regrab and self.t < start + 3 and self.row["locomotion"] != "4" and self.f("player_y") > 19.0:
            yield from self.air_point(ROPE[0], ROPE[1], duration=.025, jump_hold=0)
        self.checkpoint(f"BUNCHALZ mid-shaft coin: closest {gap:.2f}, treasure {before}->{self.row['treasure']}, "
                        f"back on rope={self.row['locomotion'] == '4'}, health {self.f('health'):.2f}")
        if not got:
            raise ValueError("missed a BUNCHALZ mid-shaft coin")

    def wind_key(self):
        # A Tony (ID DWT) guards the shaft floor. Fighting it costs about 0.3
        # health, so land and get straight back on the rope instead.
        for coin in LOWER_COINS:
            yield from self.lower_coin(coin)
        yield from super().wind_key()
        before = int(self.row["treasure"])
        yield from self.point(SHELF_COIN[0] + .15, SHELF_COIN[1], tol=.2)
        yield from self.air_point(SHELF_COIN[0], SHELF_COIN[1], duration=.9, jump_hold=.6)
        yield from self.hold(.3)
        self.checkpoint(f"BUNCHALZ shelf coin: treasure {before}->{self.row['treasure']}")
        if int(self.row["treasure"]) <= before:
            raise ValueError("missed the BUNCHALZ shelf coin")
        yield from self.shelf_pearl()
        yield from self.point(87.73, 345.75, tol=.22)


    def cross_cart(self):
        """After the usual rides, ride each CHURLZ rail once more with forward held
        from 2.55 s (northbound) or 1.5 s (southbound) after the cart trips. The
        faster arcs reach the pearls the usual 2.8 s wait passes below (72, 81)."""
        yield from super().cross_cart()
        yield from self.point(102.58, 310.27, tol=.23)
        yield from self.point(93.66, 310.27, tol=.23)
        yield from self.aim(math.pi)
        yield from self.point(93.66, 313.67, tol=.23)
        north_wait = 2.55  # 1.0-2.3 s fly over pearl 72; 2.8 s passes 2.4 below it
        yield from self.hold(north_wait)
        yield from self.hold(5.8 - north_wait, "up")
        yield from self.point(91.7, 356.34, tol=.23)
        yield from self.point(102.70, 356.44, tol=.24)
        yield from self.aim(0)
        yield from self.point(102.73, 353.02, tol=.24)
        yield from self.hold(1.5)
        yield from self.hold(4.3, "up")
        left = sorted(int(e["object"]) for e in self.frame.entities.get("TREASURE", ()) if e["home_room"] == "CHURLZ")
        self.checkpoint(f"extra CHURLZ rides: left {left}")

    def pearl(self, number):
        return next((e for e in self.frame.entities.get("TREASURE", ())
                     if e["home_room"] == "BUNCHALZ" and int(e["object"]) == number), None)

    def shelf_pearl(self):
        """The last orbiting pearl swings over the shelf's north edge at x 85.97."""
        if self.pearl(11) is None:
            return
        yield from self.point(85.97, 347.85, tol=.15)
        deadline = self.t + 8
        while self.t < deadline and self.pearl(11) is not None:
            e = self.pearl(11)
            if float(e["z"]) < 349.1:
                yield from self.air_point(85.97, 347.85, duration=.7, jump_hold=.5)
                yield from self.hold(.2)
            else:
                yield ()
        self.checkpoint(f"BUNCHALZ shelf pearl: collected={self.pearl(11) is None}")
        if self.pearl(11) is not None:
            raise ValueError("missed the last BUNCHALZ pearl")


control = CatCavesBunchCoins().control

