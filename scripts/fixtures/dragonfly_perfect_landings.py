"""Collect all sixty treasures with hard landings enabled."""
import os

from fixtures.dragonfly_perfect import DragonflyPerfect, ENTITY_NAMES
from fixtures.temple_n64 import N64Temple


class DragonflySafeLandings:
    def defeat_vent_guard(self):
        yield from N64Temple.fight_guard(self, "NICKEL", 40, straight=self.straight_strikes)

    def descend_to_sockets(self):
        # Land in the water under the bridge, then climb out beside the keys.
        health = self.f("health")
        yield from self.steer((-4.51, -15.82), 1.13)
        for keys in self.steer((-5.96, -19.58), 6):
            if self.room == "PLUNGE":
                break
            yield keys
        else:
            raise ValueError("missed the water beneath the DIVE bridge")
        yield from self.wait_for(lambda: self.row["locomotion"] == "2", 2)
        yield from self.pitch_to(1.52, 2)
        yield from self.wait_for(lambda: self.row["locomotion"] == "3", 20, "ctrl")
        self.checkpoint("surfaced in PLUNGE", ("PLUNGE",))
        yield from self.aim(1.57)
        yield from self.hold(.85, "up", "ctrl")
        yield from self.steer((-2.08, -18.8), 1.75)
        self.checkpoint("returned from the pool to the socket floor", ("DIVE",))
        if self.f("health") != health or abs(self.f("player_y") - .49) > .1:
            raise ValueError("missed the safe landing beside the sockets")
        yield from super().descend_to_sockets()


class DragonflyPerfectLandings(DragonflySafeLandings, DragonflyPerfect):
    # With Max's playable body (MR64_PLAYER_OPENING=1, the release campaign) the
    # cartridge samples turn input when a strike starts, as the retail game
    # does; keep the guard fights' strikes straight there.
    straight_strikes = os.environ.get("MR64_PLAYER_OPENING") == "1"


control = DragonflyPerfectLandings().control
