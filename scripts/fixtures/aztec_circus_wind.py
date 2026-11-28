"""Cross Aztec Circus's original post-key bounce hall and wind shaft.

Use aztec_circus_fling_return.py's feedback settings plus
the named ZHBUTT and UP traces.
"""

from fixtures.aztec_circus_fling_return import AztecCircusFlingReturn


class AztecCircusWind(AztecCircusFlingReturn):
    def player_velocity(self, axis):
        return float(self.frame.entities["PLAYER"][0]["v" + axis])

    def bounce_up_slope(self):
        yield from self.wait_for(lambda: self.f("player_z") > 35.5, 8, "x")
        yield from self.wait_for(lambda: self.player_velocity("z") < -10, 1.2)
        yield from self.wait_for(lambda: self.player_velocity("y") > 9, 1.5)

    def swing_hall(self):
        yield from self.drive(24.86, 22.95, .53)
        self.checkpoint("entered the original post-key route", ("SWINGHAL",))
        # Coast against the far bumper. Braking before the lower pad
        # converts its backward speed into lift leaves Max under the exit.
        yield from self.bounce_up_slope()
        self.checkpoint("bounced up the original Swing Hall slope")
        deadline = self.t + 3
        while self.t < deadline:
            y, z = self.f("player_y"), self.f("player_z")
            if 8.9 < y < 9.8 and 29.8 < z < 32.25 and self.player_velocity("y") > 9:
                break
            yield self.steering(24.81, 31.27)
        else:
            raise ValueError("missed the original middle bumper")
        self.checkpoint("bounced from the original middle bumper")
        yield from self.drive(24.81, 36.57, 2.16)
        if self.f("player_y") < 12.7 or abs(self.player_velocity("y")) > .4:
            raise ValueError("missed the original Swing Hall exit shelf")
        yield from self.drive(22.61, 36.54, .30, jump=True)
        yield from self.drive(22.61, 36.54, .83)
        self.checkpoint("crossed the original Swing Hall", ("TOCHICK",))
        for x, z, t in ((18.20, 36.54, 1.48), (15.20, 36.53, 1.05),
                        (12.47, 36.53, 1.10), (9.88, 36.53, 1.04)):
            yield from self.drive(x, z, t)
        self.checkpoint("reached the original three-button room", ("HELP",))

    def open_wind_shaft(self):
        # Complete the button set at the center button, then step up to
        # the first block before jumping. The blocks hold for five seconds.
        for x, z, seconds in ((6.94, 33.32, 1.65), (6.90, 39.29, 2.18),
                              (7.94, 36.31, 1.18)):
            yield from self.drive(x, z, seconds)
        yield from self.wait_for(lambda: not self.active("ZHBUTT"), .65)
        self.checkpoint("activated the original block puzzle", ("HELP",))
        yield from self.drive(5.53, 36.31, .80)
        for x, seconds, height in ((4.11, 1.00, 5.88), (1.69, 1.07, 6.87),
                                   (-.85, 1.07, 7.87), (-3.74, 1.39, 9.5)):
            yield from self.drive(x, 36.31, .23, jump=True)
            yield from self.drive(x, 36.31, seconds - .23)
            if self.f("player_y") < height:
                raise ValueError(f"missed the original raised block or shaft near X={x}")
        if not self.active("UP"):
            raise ValueError("the original shaft did not activate")
        self.checkpoint("jumped across the original rising blocks")
        deadline = self.t + 6
        while self.room != "TOBOSS" and self.t < deadline:
            yield self.steering(-3.68, 36.42, maximum=3.5)
        self.checkpoint("rose through the original wind shaft", ("TOBOSS",))

    def play(self):
        yield from super().play()
        yield from self.swing_hall()
        yield from self.open_wind_shaft()


control = AztecCircusWind().control
