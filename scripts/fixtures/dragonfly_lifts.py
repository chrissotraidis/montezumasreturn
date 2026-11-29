"""Carry both original discs to HICHAIR, then ride its lifts to TSQUARE."""

from fixtures.dragonfly_sockets import DragonflySockets
from fixtures.steering import steer_world


class DragonflyLifts(DragonflySockets):
    steer = steer_world

    def lift(self, name):
        return next(float(row["y"]) for row in self.frame.entities[name]
                    if row["active"] == "1")

    def play(self):
        yield from super().play()
        yield from self.reach_first_lift()
        yield from self.ride_lifts()

    def reach_first_lift(self):
        yield from self.steer_water(-16.65, 18.18, 3.12, True)

    def ride_lifts(self):
        self.phase = "swimming below the first HICHAIR lift"
        yield from self.swim_to(-16.68, 3.55, 11.7, 14, .58,
                                lambda: self.f("player_z") < 12 and self.f("player_y") > 2.2)
        self.phase = "boarding the low HICHAIR lift"
        yield from self.swim_to(-16.68, 3.64, 9.93, 10, .55,
                                lambda: self.f("player_y") > 6.3 and self.f("player_z") < 11.6)
        yield from self.ride_boarded_lift()

    def ride_boarded_lift(self):
        self.checkpoint("lifted out of the HICHAIR water")
        yield from self.steer((-16.68, 10.92), .80)
        self.phase = "waiting for the two lifts to align"
        yield from self.wait_for(lambda: self.lift("RUSTL") > 18.2 and self.lift("RUSTH") < 19.25
                                 and self.f("player_y") > 18.6, 16)
        yield from self.steer((-16.69, 14.30), 1.04, jump=True)
        self.phase = "riding the high HICHAIR lift"
        yield from self.wait_for(lambda: self.f("player_y") > 30 and self.f("player_z") > 13, 13)
        self.checkpoint("riding up the high HICHAIR lift")
        yield from self.steer((-16.70, 13.51), .61)
        yield from self.wait_for(lambda: self.f("player_y") > 35.3, 5)
        self.checkpoint("reached the high HICHAIR lift")
        # Land on the intermediate upper slab before the last doorway gap.
        yield from self.steer((-16.70, 9.34), 1.26, jump=True)
        yield from self.steer((-16.70, 9.22), .58)
        if self.f("player_y") < 36.4:
            raise ValueError("missed the upper HICHAIR slab")
        self.checkpoint("landed on the upper HICHAIR slab")
        yield from self.cross_upper_slab()

    def cross_upper_slab(self):
        yield from self.steer((-16.70, 8.45), .48)
        yield from self.steer((-16.70, 5.36), 1.12, jump=True)
        self.checkpoint("reached TSQUARE", ("TSQUARE",))


control = DragonflyLifts().control
