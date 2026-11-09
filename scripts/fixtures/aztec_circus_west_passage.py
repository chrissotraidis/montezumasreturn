"""Cross the Aztec Circus paddle and lava bridge to raise the original key cage.

Use aztec_circus_fan.py's settings, add PADKEYHA to the anonymous room list,
and trace HIGLEN.
"""

from fixtures.aztec_circus_fan import AztecCircusFan


class AztecCircusWestPassage(AztecCircusFan):
    def paddle_x(self):
        return float(self.moving_model("PADKEYHA", 13.77, 122.04)["x"])

    def cross_paddle(self):
        self.phase = "crossing the original swinging paddle"
        yield from self.drive(17.25, 122.10, .66)
        previous_x = self.paddle_x()
        deadline = self.t + 5
        while self.t < deadline:
            x = self.paddle_x()
            if x >= 15.21 > previous_x:
                break
            previous_x = x
            yield self.steering(17.25, 122.10, maximum=1.45)
        else:
            raise ValueError("paddle did not reach the passing phase")
        yield from self.drive(9.67, 122.13, 2.35, maximum=4.30)
        yield from self.drive(9.30, 122.12, .55)
        yield from self.drive(7.21, 122.12, .38, jump=True)
        yield from self.drive(7.21, 122.12, .79)
        self.checkpoint("crossed the paddle into the west key room", ("LAVA",))

    def raise_cage(self):
        self.phase = "crossing the original lava bridge"
        yield from self.drive(4.04, 122.10, 1.08)
        yield from self.drive(.30, 122.11, .42, jump=True)
        yield from self.drive(.31, 122.11, .95)
        if self.f("player_y") < 2:
            raise ValueError("missed the original lava bridge")
        for x, z, seconds in ((-11.50, 122.12, 3.75), (-23.80, 122.12, 3.75),
                              (-33.61, 122.11, 3.15)):
            yield from self.drive(x, z, seconds)
        if self.active("HIGLEN"):
            raise ValueError("did not activate the original cage trigger")
        self.checkpoint("triggered the original key cage", ("LAVA",))

    def play(self):
        yield from super().play()
        yield from self.cross_paddle()
        yield from self.raise_cage()


control = AztecCircusWestPassage().control
