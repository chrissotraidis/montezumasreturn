"""Rat Race: take the 12 RBOSS treasures round the arena wall after the boss.

Builds on rat_vator_pearls. Once the Boss Rat falls, 12 treasures appear one
at a time, about 2 s apart, in a 12-unit circle around the arena centre
(151.0, 12.0) on the outer floor. Max follows the circle toward each one as it
appears (straight lines would cross the island), then returns to the island
and the hatch as before.
"""
import math

from fixtures.rat_vator_pearls import ENTITY_FRAMES, ENTITY_NAMES, RatVatorPearls

ARENA = (151.0, 12.0)
RING = 11.9


class RatArenaRing(RatVatorPearls):
    ring_done = False

    def arena_left(self):
        return [(float(e["x"]), float(e["z"])) for e in self.frame.entities.get("TREASURE", ())
                if e["home_room"] == "RBOSS"]

    def exit_arena(self, room):
        if not self.ring_done:
            self.ring_done = True
            yield from self.arena_ring()
        yield from super().exit_arena(room)

    def arena_ring(self):
        self.phase = "following the RBOSS treasure ring"
        seen = set()
        end = self.t + 90
        while self.t < end:
            listed = self.arena_left()
            seen.update((round(x, 1), round(z, 1)) for x, z in listed)
            if len(seen) >= 12 and not listed:
                break
            x, _, z, _ = self.xyzh()
            here = math.atan2(z - ARENA[1], x - ARENA[0])
            if not listed:
                angle = here
            else:
                diffs = [math.remainder(math.atan2(tz - ARENA[1], tx - ARENA[0]) - here, math.tau)
                         for tx, tz in listed]
                diff = min(diffs, key=abs)
                angle = here + max(-.35, min(.35, diff))
            yield self.steer(ARENA[0] + RING * math.cos(angle), ARENA[1] + RING * math.sin(angle))
        self.checkpoint(f"arena ring: saw {len(seen)}, {len(self.arena_left())} left")


control = RatArenaRing().control

