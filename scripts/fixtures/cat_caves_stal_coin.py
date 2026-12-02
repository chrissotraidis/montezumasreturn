"""Probe: the STALFALZ coin floating above the stalactite hall floor."""

from fixtures.cat_caves_lower_cave import CatCavesLowerCave, ENTITY_NAMES

COIN = (88.56, 255.19)


class CatCavesStalCoin(CatCavesLowerCave):
    def hop(self, x, z, floor, label):
        if label == "stalactite 1" and not getattr(self, "stal_coin_tried", False):
            self.stal_coin_tried = True
            before = int(self.row["treasure"])
            for attempt in range(4):
                yield from self.point(COIN[0], COIN[1] + .6, tol=.25, seconds=3)
                peak = 0
                for keys in self.air_point(COIN[0], COIN[1], duration=1.1, jump_hold=.6):
                    peak = max(peak, self.f("player_y"))
                    yield keys
                self.checkpoint(f"jump peak y={peak:.2f}")
                yield from self.hold(.4)
                self.checkpoint(f"stalactite coin attempt {attempt} y={self.f('player_y'):.2f} treasure={self.row['treasure']}")
                if int(self.row["treasure"]) > before:
                    break
            yield from self.point(92.04, 254.92, tol=.3, seconds=4)
            yield from self.point(91.78, 255.3, tol=.3, seconds=3)
        yield from super().hop(x, z, floor, label)


control = CatCavesStalCoin().control

