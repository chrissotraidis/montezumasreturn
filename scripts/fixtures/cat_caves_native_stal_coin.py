"""Original Mac probe: can Max reach the floating STALFALZ coin?

Follows the ordinary Cat route to the first stalactite, then jumps toward the
coin at (88.56, 35.39, 255.19) from each of the first three stalactites.
"""

from fixtures.cat_caves_turtle import CatCavesTurtle as CatCaves

COIN = (88.56, 255.19)


class CatCavesNativeStalCoin(CatCaves):
    done = False

    def jump_at_coin(self, label):
        before = int(self.row["treasure"])
        peak = -1e9
        start = self.t
        for keys in self.air_point(COIN[0], COIN[1], duration=1.3, jump_hold=.6):
            peak = max(peak, self.f("player_y"))
            yield keys
        self.checkpoint(f"coin jump from {label}: peak y={peak:.2f} treasure {before}->{self.row['treasure']}")
        self.done = True

    def hop(self, x, z, floor, label):
        yield from super().hop(x, z, floor, label)
        if label == "stalactite 1":
            yield from self.jump_at_coin(label)

    def control(self, frame):
        if self.done:
            return None
        return super().control(frame)


control = CatCavesNativeStalCoin().control

