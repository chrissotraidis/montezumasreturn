"""Collect the tilted balance-beam gem and the high conveyor-rope gem."""
from fixtures.lair_bouncer_pearls import ENTITY_FRAMES, ENTITY_NAMES, LairBouncerPearls


class LairPerfect(LairBouncerPearls):
    def cross_balance_door(self):
        initial = self.f("treasure")
        for x, z, seconds in ((-47.14, -15.8, 1.55), (-46.85, -8.35, 2.7),
                              (-49.12, -8.35, 1.25)):
            yield from self.exact(x, z, seconds)
        yield from self.wait_for(lambda: self.player_velocity("y") > 8, 4, "z")
        yield from self.wait_for(lambda: self.f("player_z") > .7, 4, "x")
        for x, z, seconds in ((-49.1, 4.39, 2), (-44, 4.39, 2.35), (-44, 2.75, 1.15)):
            yield from self.settle(x, z, seconds)
        for _ in range(140):
            if self.f("player_x") > -42.15:
                break
            yield self.steer(-38, 2.75)
        # Jump around the narrow end of the divider, then jump off the rising beam.
        jump_end = 0
        for tick in range(185):
            x = self.f("player_x")
            if not jump_end and x > -37.35:
                jump_end = tick + 48
            keys = self.steer(-34.51, 2.75 if x < -40.65 else 4.15)
            if tick < 60 or tick < jump_end:
                keys.append("ctrl")
            yield keys
        if self.f("treasure") != initial + 1:
            raise ValueError("missed the balance-beam gem")
        for x, z, seconds in ((-34.51, 4.15, 1.5), (-34.51, -8, 4.2),
                              (-34.5, -15.8, 3.5), (-47.14, -15.8, 4.8)):
            yield from self.settle(x, z, seconds)
        yield from super().cross_balance_door()

    def leave_conveyor_rope(self):
        initial = self.f("treasure")
        yield from self.hold(1.4, "up")
        for tick in range(600):
            if self.f("treasure") > initial:
                break
            yield ["up" if (tick // 36) % 2 else "down"]
        else:
            raise ValueError("missed the high CONNIE gem")
        yield from self.hold(1.2, "up")
        yield from self.hold(.095, "up", "ctrl")


control = LairPerfect().control
