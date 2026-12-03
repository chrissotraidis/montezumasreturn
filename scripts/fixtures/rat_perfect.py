"""Follow the normal Rat Race ramps, shaft, flowers and boss arena."""
from fixtures.rat_flower_rings import ENTITY_FRAMES, ENTITY_NAMES, RatFlowerRings


class RatPerfect(RatFlowerRings):
    fork_column_taken = False
    ramp_gems = {
        (55.28, -13.82): (55.32, -13.74),
        (58.37, -14.29): (58.73, -14.27),
        (59.57, -17.29): (59.60, -17.46),
        (56.25, -21.38): (56.09, -21.47),
        (53.68, -20.88): (53.05, -20.82),
    }

    def steer(self, x, z):
        if (self.phase == "riding the original SPINDY bumper" and
                self.f("player_y") < 2.2 and self.player_v("y") > 0):
            return super().steer(20.73, 18.82)
        return super().steer(x, z)

    def point(self, x, z, seconds):
        if (x, z) == (124.64, -50.03):
            # The ring rotates past the north edge of the well. Approach
            # along the rim, hopping as each pearl passes overhead.
            yield from super().point(128.2, -50.03, (132.4 - 128.2) / 3.2)
            for tick in range(231):
                keys = self.steer(128.2, -50.03)
                if tick % 52 < 25:
                    keys.append("ctrl")
                if tick % 14 < 7:
                    keys.append("space")
                yield keys
        yield from super().point(x, z, seconds)

    def wait_for(self, predicate, timeout, *keys):
        if self.phase == "catching the original SPIRAL descent rope" and keys == ("down",):
            yield from self.hold(1.05, "up")
        yield from super().wait_for(predicate, timeout, *keys)

    def hop_on_ramp(self, x, z, ticks, jump_ticks):
        for tick in range(ticks):
            keys = self.steer(x, z)
            if tick < jump_ticks:
                keys.append("ctrl")
            yield keys

    def jump(self, run, takeoff, land, duration=1.13):
        yield from super().jump(run, takeoff, land, duration)
        if self.returning_with_flower_key and land == (91.59, -18.55) and not self.fork_column_taken:
            self.fork_column_taken = True
            yield from self.collect_fork_column()
        if self.room == "WELCOME" and land in self.ramp_gems:
            x, z = self.ramp_gems[land]
            yield from self.point(x, z, .4)
            yield from self.hop_on_ramp(x, z, 60, 35)
            if land in ((55.28, -13.82), (59.57, -17.29)):
                for _ in range(4):
                    pearls = self.frame.entities.get("TREASURE", ())
                    if not any(r["home_room"] == "WELCOME" and abs(float(r["x"]) - x) < .08 for r in pearls):
                        break
                    yield from self.point(x, z, .6)
                    yield from self.hop_on_ramp(x, z, 100, 44)

    def collect_fork_column(self):
        yield from self.hold(.065)
        while self.f("player_x") < 92:
            yield self.steer(94.35, -20.84)
        yield from self.hop_on_ramp(94.35, -20.84, 170, 32)
        self.checkpoint("descended through the five fork pearls")
        for x, z, seconds in ((94.35, -24, 1.4), (94.35, -29.2, 2.1),
                              (81.25, -29.22, 4.6), (80.70, -20.69, 2.85)):
            yield from self.point(x, z, seconds)
        yield from self.hop_on_ramp(83.1, -20.69, 83, 35)
        yield from self.point(84.20, -20.70, .95)
        yield from self.jump((87.26, -20.72), (88.17, -20.48), (91.59, -18.55))


control = RatPerfect().control
