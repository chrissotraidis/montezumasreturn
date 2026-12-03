"""Collect both FLOWER rings and all six SWEEP pearls on the normal Rat route."""
from fixtures.rat_key import RatKey
from fixtures.rat_sweep_pearls import ENTITY_FRAMES, ENTITY_NAMES, RatSweepPearls


class RatFlowerRings(RatSweepPearls):
    def jump_sweep_beam(self, x, z, timeout=1.62):
        if z == -27:
            yield from super().jump_sweep_beam(x, z, timeout)
        else:
            landing_x = {-29.85: 141.73, -32.72: 134.73}.get(z, x)
            yield from RatKey.jump_sweep_beam(self, landing_x, z, 2.5)
        if z == -35.54:
            yield from self.point(138.24, z, .32)
            for tick in range(76):
                keys = self.steer(138.34, -38.91)
                if tick < 32:
                    keys.append("ctrl")
                yield keys
            return
        far_edge = 134.73 if z == -29.85 else 141.73
        start = self.t
        while self.t < start + 3.4:
            keys = self.steer(far_edge, z)
            if (self.t - start) % .98 < .60:
                keys.append("ctrl")
            yield keys

    def point(self, x, z, seconds):
        if z == -42.06:
            yield from self.hold(3.5)
        if z in (-47.35, -50.67):
            # Walk under the low ceiling in the guarded shaft approach.
            deadline = self.t + 4
            while self.t < deadline:
                keys = self.steer(x, z)
                if int(self.row["tick"]) % 14 < 7:
                    keys.append("space")
                yield keys
                if abs(self.f("player_z") - z) < .15:
                    break
            return
        yield from super().point(x, z, seconds)

    def dive_to_flower(self, center_x):
        yield from self.point(center_x, 14.82, 1.5)
        yield from self.aim(.7854)
        yield from self.point(center_x, 16.4, 1.8)
        # Full forward and left at this heading run straight north. Take off
        # from the lip, then brake over the rotating pearls and the centre gem.
        deadline = self.t + 3
        while self.f("player_z") > 13.30 and self.t < deadline:
            yield ("up", "z")
        for tick in range(220):
            keys = ["up", "z"] if self.f("player_z") > 7.92 else self.steer(center_x, 7.427)
            if tick < 38:
                keys.append("ctrl")
            yield keys
        remaining = self.frame.entities.get("TREASURE", ())
        if any(r["home_room"] == "FLOWER" and abs(float(r["x"]) - center_x) < 1.1 for r in remaining):
            raise ValueError("missed a pearl or gem on the FLOWER dive")
        self.checkpoint("collected the eight flower pearls and centre gem")
        yield from self.reset_flowers()

    def cross_flowers(self):
        yield from self.reach_west_flower_balcony()
        yield from self.dive_to_flower(116.01)
        yield from self.reach_west_flower_balcony()
        yield from self.cross_flower_petals()
        yield from self.dive_to_flower(126.01)
        yield from super().cross_flowers()


control = RatFlowerRings().control
