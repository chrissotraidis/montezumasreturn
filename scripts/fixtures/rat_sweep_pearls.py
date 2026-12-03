"""Take the three west SWEEP pearls and enter the well under guard."""
from fixtures.rat_arena_ring import ENTITY_FRAMES, ENTITY_NAMES, RatArenaRing


class RatSweepPearls(RatArenaRing):
    def jump_sweep_beam(self, x, z, timeout=1.62):
        west = 134.73
        yield from super().jump_sweep_beam(west if -35 < z < -28 else x, z, 2.5)
        if z == -27:
            deadline = self.t + 3.2
            while self.t < deadline and abs(self.f("player_x") - west) > .4:
                yield self.steer(west, z)
            for tick in range(56):
                keys = self.steer(west, z)
                if tick < 23:
                    keys.append("ctrl")
                yield keys

    def point(self, x, z, seconds):
        for keys in super().point(x, z, seconds):
            if self.room in ("TOWELL", "TOOWELL", "INTOIT") and not self.key_earned:
                keys = list(keys)
                tick = int(self.row["tick"])
                if tick % 50 < 25:
                    keys.append("ctrl")
                if tick % 14 < 7:
                    keys.append("space")
            yield keys


control = RatSweepPearls().control
