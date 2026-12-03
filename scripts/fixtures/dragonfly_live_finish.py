"""Complete normal Dragonfly with the interactive cartridge's 16 ms input clock."""
import os

from fixtures.temple_n64 import N64Temple
from fixtures.dragonfly_n64_finish import DragonflyN64Finish, ENTITY_NAMES


class DragonflyLiveFinish(DragonflyN64Finish):
    opening_pearls = 3
    swarm_gap = .85
    zing_alignment = .112

    def zing_disc(self):
        # Line up with the launcher before crossing to the rebound ledges.
        yield from self.hold(self.zing_alignment, "z")
        yield from super().zing_disc()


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


class OrdinaryDragonfly(DragonflySafeLandings, DragonflyLiveFinish):
    straight_strikes = os.environ.get("MR64_PLAYER_OPENING") == "1"


control = OrdinaryDragonfly().control
