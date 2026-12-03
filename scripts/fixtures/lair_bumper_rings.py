"""Use the BOHALLT bumper and bridge approach to collect three pearl rings."""
import math

from fixtures.lair_sliding_pearls import ENTITY_FRAMES, ENTITY_NAMES, LairSlidingPearls


class LairBumperRings(LairSlidingPearls):
    def west_release(self):
        return self.f("player_x") < -59.32 and self.f("player_y") > 26.95 and self.player_velocity("x") < -1.5

    def exact(self, x, z, seconds):
        if (x, z) == (-.55, 5.75) and self.room == "BOHALLT":
            for center in (15.38, 10.04):
                for index in range(17):
                    angle = index * math.tau / 8
                    yield from super().exact(-.51 + 1.47 * math.cos(angle),
                                             center + 1.47 * math.sin(angle), .68)
        if (x, z) == (-43.45, 65.9) and self.room == "BEGINT":
            yield from super().exact(-43.55, 60.82, 2)
            for _ in range(18):
                yield from self.hold(.20)
                yield from self.hold(.56, "ctrl")
        yield from super().exact(x, z, seconds)


control = LairBumperRings().control
