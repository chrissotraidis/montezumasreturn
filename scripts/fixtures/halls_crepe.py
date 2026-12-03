"""Use the original Crepe flinger to reach the Halls wheel bridge.

Run with halls_flippers.py's feedback options.
"""

from fixtures.halls_flippers import HallsFlippers


class HallsCrepe(HallsFlippers):
    def crepe_flinger(self):
        self.phase = "approaching the original Crepe flinger"
        for x, z, seconds in ((58.13, -160.42, 1.15), (58.12, -157.03, 1.32),
                              (55.21, -156.55, 1.13)):
            yield from self.steer((x, z), seconds)
        self.checkpoint("reached the original Crepe flinger", ("CREPE",))
        # Jump over the raised near lip. Its original trigger rotates the
        # board underneath Max and throws him to the upper west floor.
        yield from self.steer((48.00, -156.55), .25, jump=True)
        for _ in range(22):
            yield from self.steer((44.25, -156.55), .18)
        if self.f("player_y") < 34.78:
            raise ValueError("missed the original upper Crepe floor")
        self.checkpoint("landed on the original upper Crepe floor", ("CREPE",))
        yield from self.leave_upper_crepe_floor()

    def leave_upper_crepe_floor(self):
        for x, z, seconds in ((43.46, -154.12, 1.08), (35.13, -154.10, 2.63),
                              (35.09, -151.80, .99), (35.09, -149.72, .92),
                              (32.28, -149.72, 1.13), (26.17, -149.55, 2.10)):
            yield from self.steer((x, z), seconds)
        self.checkpoint("reached the original Wheels launch ledge", ("WHEELS",))

    def play(self):
        yield from super().play()
        yield from self.crepe_flinger()


control = HallsCrepe().control
