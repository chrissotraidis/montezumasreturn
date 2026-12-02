"""Probe: reach the floating STALFALZ coin from the third stalactite."""

import math

from fixtures.cat_caves_bunch_coins import CatCavesBunchCoins, ENTITY_NAMES

COIN = (88.56, 35.39, 255.19)


class CatCavesStalCoin(CatCavesBunchCoins):
    def hop(self, x, z, floor, label):
        yield from super().hop(x, z, floor, label)
        if label == "stalactite 3" and not getattr(self, "stal_coin_tried", False):
            self.stal_coin_tried = True
            before = int(self.row["treasure"])
            gap, peak = 9.0, 0.0
            start = self.t
            for keys in self.air_point(COIN[0], COIN[2], duration=1.6, gain=9, jump_hold=.6):
                px, py, pz, _ = self.xyzh()
                gap = min(gap, math.dist((px, py, pz), COIN))
                peak = max(peak, py)
                yield keys
            yield from self.hold(.4)
            self.checkpoint(f"stalactite coin from stalactite 3: closest {gap:.2f} peak {peak:.2f} "
                            f"treasure {before}->{self.row['treasure']} health {self.f('health'):.2f}")
            # Climb back: stalactite 1, 2, 3 again.
            yield from self.point(92.04, 254.92, tol=.3, seconds=5)
            yield from self.point(91.78, 255.3, tol=.3, seconds=3)
            for args in ((91.8, 252.35, 33.35, "stalactite 1 again"), (91.85, 247.92, 34.13, "stalactite 2 again"),
                         (87.82, 249.68, 34.92, "stalactite 3 again")):
                yield from super().hop(*args)


control = CatCavesStalCoin().control

