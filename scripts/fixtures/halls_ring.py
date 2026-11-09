"""Carry the earned east cube into the normal Halls conveyor branch.

Use halls_east_cube.py's feedback options.
"""

from fixtures.halls_east_cube import HallsEastCube


class HallsRing(HallsEastCube):
    def enter_ring(self):
        for x, z, seconds in ((3.23, -203.08, 1.02), (3.23, -208.35, 1.90),
                              (-1.30, -208.35, 1.53)):
            yield from self.steer((x, z), seconds)
        self.checkpoint("entered the original spinning ring corridor", ("RING",))

    def cross_ring(self):
        self.phase = "crossing the original spinning rings"
        for ring, takeoff in enumerate((-212.03, -217.03, -222.03), 1):
            deadline = self.t + 28
            while self.f("player_z") > takeoff - 2.75 and self.t < deadline:
                while (self.f("player_z") > takeoff or self.f("player_y") > .62) and self.t < deadline:
                    yield from self.steer((-1.30, takeoff - 2.00), .01, maximum=4.05)
                if self.t >= deadline:
                    break
                yield from self.steer((-1.30, takeoff - 3.90), .26, jump=True, maximum=4.10)
                yield from self.steer((-1.30, takeoff - 3.90), .88, maximum=4.10)
            if self.f("player_z") > takeoff - 2.75:
                raise ValueError(f"did not pass original ring {ring}")
            self.checkpoint(f"passed original ring {ring}")
        yield from self.steer((-1.25, -230.10), 2.45)
        self.checkpoint("crossed the three original spinning rings", ("TOCONMAN",))

    def enter_conman(self):
        for x, z, seconds in ((-1.24, -231.69, 1.12), (-4.58, -231.69, 1.48),
                              (-5.70, -234.22, 1.00)):
            yield from self.steer((x, z), seconds)
        self.checkpoint("reached the original conveyor launch shelf", ("CONMAN",))

    def play(self):
        yield from super().play()
        yield from self.leave_east_cube()
        yield from self.enter_ring()
        yield from self.cross_ring()
        yield from self.enter_conman()


control = HallsRing().control
