"""Swim from the original DIVE plunge to the east branch's GUN pool."""

from fixtures.dragonfly_lifts import DragonflyLifts


class DragonflyPipe(DragonflyLifts):
    def play(self):
        yield from super().play()
        yield from self.enter_dive()
        yield from self.swim_pipe()

    def enter_dive(self):
        for x, z, duration in ((-16.08, 2.64, 1.02), (-14.64, .72, .85), (-14.16, -1.20, .76),
                       (-14.16, -5.10, 1.27), (-13.88, -6.0, .54), (-11.1, -8.48, 1.28),
                       (-8.25, -9.54, 1.1), (-5.64, -9.91, 1.03), (-3.25, -12.00, 1.16),
                       (-2.05, -13.55, .82)):
            yield from self.steer((x, z), duration)
        self.checkpoint("entered DIVE", ("DIVE",))

    def swim_pipe(self):
        yield from self.steer((-4.51, -15.82), 1.13)
        yield from self.steer((-5.97, -19.52), 1.38)
        self.phase = "dropping into the original pipe"
        yield from self.wait_for(lambda: self.room == "PLUNGE", 8)
        self.checkpoint("entered PLUNGE", ("PLUNGE",))
        yield from self.swim_to(-5.94, -12.8, -19.55, 8.5, .53,
                                lambda: self.f("player_y") < -12.24)
        self.checkpoint("at the base of PLUNGE")
        for room, x, y, z in (
            ("PLDOWN", -2.45, -13.18, -19.55),
            ("PL2DOWN", 6.19, -22.24, -19.6),
            ("PL2DOWN", 8.51, -22.18, -21.86),
            ("PL2DOWN", 10.24, -22.13, -24.02),
            ("PL2DOWN", 10.70, -22.11, -26.15),
            ("PL2UP", 12.49, -22.09, -28.16),
            ("PL2UP", 15.79, -22.11, -24.89),
            ("PL2UP", 16.56, -22.11, -22.36),
            ("PLUP", 18.84, -22.13, -19.32),
            ("PLUP", 21.59, -21.84, -19.27),
            ("GUN", 21.65, -9.52, -19.24),
        ):
            self.phase = f"swimming through {room} toward {(x, y, z)}"
            yield from self.swim_to(x, y, z, 9, .52)
            self.checkpoint(f"reached pipe waypoint {room}")
        self.phase = "surfacing in GUN"
        yield from self.swim_to(22.52, -5.72, -19.25, 9, .48,
                                lambda: self.f("air") > .99 and self.f("player_y") > -5.9)
        self.checkpoint("surfaced in GUN", ("GUN",))


control = DragonflyPipe().control
