"""Collect both Waterway pearls and the three UPWEGO gems en route to the ordinary Temple exit."""
from fixtures.temple_entrance_treasure import steer
from fixtures.temple_james_handle import HandleFinish


class LiftGems(HandleFinish):
    def collect_waterway_pearls(self):
        before = int(self.row["treasure"])
        yield from self.steer((-52.62, -40.78), 2.0)
        yield from super().collect_waterway_pearls()
        if int(self.row["treasure"]) != before + 2:
            raise ValueError("missed a Waterway pearl")

    def ride_lift(self):
        before = int(self.row["treasure"])
        deadline = self.t + 20
        while self.f("player_y") <= 1.0:
            if self.t >= deadline or self.row["locomotion"] != "4":
                raise ValueError("lost the rising bar in UPWEGO")
            target = (-8.96, -121.46) if self.f("player_y") < -5.3 else (-10.02, -121.79)
            yield steer(self.row, self.frame.entities["PLAYER"][0], *target)
        if int(self.row["treasure"]) != before + 3:
            raise ValueError("missed an UPWEGO lift gem")


control = LiftGems().control
