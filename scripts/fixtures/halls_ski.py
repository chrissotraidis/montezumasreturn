"""Take the original curved tunnel and ski jump to the east cube guard.

Use halls_wheels.py's feedback options.
"""

from fixtures.halls_wheels import HallsWheels


class HallsSki(HallsWheels):
    def curved_tunnel(self):
        self.phase = "running below the original curved tunnel divider"
        deadline = self.t + 7
        while self.f("player_x") > 12.03 and self.t < deadline:
            yield from self.steer((10.12, -117.54), .01)
        if self.f("player_x") > 12.03:
            raise ValueError("did not reach the original curved tunnel slope")
        # Jump while moving uphill; stopping on the ledge loses the
        # vertical momentum required to reach the raised doorway.
        yield from self.steer((10.12, -117.54), .26, jump=True)
        for _ in range(7):
            yield from self.steer((10.12, -117.54), .18)
        self.checkpoint("jumped out of the original curved tunnel", ("TSQ",))

    def enter_ski_slope(self):
        for x, z, seconds in ((8.06, -117.54, .96), (8.06, -120.44, 1.18),
                              (8.04, -125.40, 1.74), (8.02, -132.71, 2.20),
                              (8.02, -134.26, .90)):
            yield from self.steer((x, z), seconds)
        yield from self.wait_for(lambda: self.room == "SKIING", 5)
        self.checkpoint("entered the original ski slope", ("SKIING",))

    def ski_slope(self):
        yield from self.enter_ski_slope()
        yield from self.ride_ski_jump()
        if self.f("player_y") < 20.60 or self.f("player_z") > -172.40:
            raise ValueError("missed the far side of the original ski jump")
        self.checkpoint("landed the original ski jump", ("SKIING",))
        deadline = self.t + 9
        while self.room != "KILLER" and self.t < deadline:
            yield from self.steer((8.02, -185.75), .24, maximum=4.15)
        self.checkpoint("entered the original east cube guard room", ("KILLER",))

    def ride_ski_jump(self):
        # Keep the original downhill speed. Braking on the slope
        # leaves the jump short of the far ledge.
        takeoff_z = -158.62
        deadline = self.t + 15
        while self.f("player_z") > takeoff_z and self.t < deadline:
            yield ("z",)
        if self.f("player_z") > takeoff_z:
            raise ValueError("did not reach the original ski jump")
        yield from self.hold(.23, "z", "ctrl")
        for _ in range(11):
            yield from self.hold(.17, "z")

    def play(self):
        yield from super().play()
        yield from self.curved_tunnel()
        yield from self.ski_slope()


control = HallsSki().control
