"""Collect the original west octagonal key and observe the retracting floor."""

from fixtures.dragonfly_nickpit import DragonflyNickpit


class DragonflyWestKey(DragonflyNickpit):
    def play(self):
        yield from super().play()
        score = int(self.row["score"])
        yield from self.steer((-45.19, -97.42), 1.08)
        self.checkpoint("on the original pit walkway")
        yield from self.steer((-45.18, -111.6), 4.63)
        if self.f("player_y") < 35:
            raise ValueError("fell before reaching the original key")
        self.checkpoint("at the far end of the pit walkway")
        yield from self.steer((-45.185, -116.41), 1.34, jump=True, maximum=4.45)
        if int(self.row["score"]) != score + 1000:
            raise ValueError("west key did not award its original 1,000 points")
        self.checkpoint("collected the original west key", ("NICKPIT",))
        yield from self.hold(3)
        if self.f("player_y") > 31:
            raise ValueError("expected the original walkway and platform to retract")
        self.checkpoint("landed on the floor of NICKPIT", ("NICKPIT",))


control = DragonflyWestKey().control
