"""Carry both discs from WRITE, install them and ride the two HICHAIR lifts."""
from fixtures.dragonfly_lifts import DragonflyLifts
from fixtures.dragonfly_n64_write_return import DragonflyWriteReturn


class DragonflyN64Lifts(DragonflyWriteReturn, DragonflyLifts):
    def play(self):
        yield from DragonflyWriteReturn.play(self)
        yield from self.return_to_hichair()
        # On the pool surface, the directional keys move Max to the shallow ramp.
        yield from self.aim(0)
        yield from self.steer_water(-16.64, 47.18, 16)
        self.checkpoint("landed on the HICHAIR south shore")
        yield from self.steer_water(-24.87, 47.65, 2.7)
        yield from self.steer_water(-24.86, 18.54, 9.15)
        if not self.active("DISCSL"):
            raise ValueError("west disc was not installed")
        self.checkpoint("placed the west disc")
        yield from self.steer_water(-24.87, 47.5, 10)
        yield from self.steer_water(-8.24, 47.52, 5.2)
        yield from self.steer_water(-8.24, 18.55, 9.15)
        if not self.active("DISCSR"):
            raise ValueError("east disc was not installed")
        self.checkpoint("placed the east disc")
        yield from self.leave_east_socket()
        self.phase = "waiting for the pool respawn after the east socket"
        yield from self.wait_for(lambda: self.f("lives") == 2, 12)
        yield from self.wait_for(lambda: self.room == "HICHAIR" and self.row["locomotion"] == "2", 12)
        if not all(self.active(n) for n in ("DISCSL", "DISCSR")):
            raise ValueError("lost installed discs at the pool respawn")
        self.checkpoint("pool respawn with both discs installed")
        yield from self.ride_lifts()

    def leave_east_socket(self):
        yield from self.hold(2)


ENTITY_NAMES = ("FBZOO", "FZONE", "DISCSL", "DISCSR", "RUSTL", "RUSTH")
control = DragonflyN64Lifts().control
