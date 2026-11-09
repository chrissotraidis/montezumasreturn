"""Carry the original Aztec Circus key back through the reopened north door.

Use aztec_circus_west_key.py's feedback settings and trace NLINK.
"""

from fixtures.aztec_circus_west_key import AztecCircusWestKey


class AztecCircusKeyReturn(AztecCircusWestKey):
    def return_across_lava(self):
        self.phase = "carrying the west key back across lava"
        for x, z, seconds in ((-38.57, 123.67, 1.37), (-33.25, 123.67, 1.80),
                              (-28.55, 123.68, 1.68), (-17.10, 122.18, 3.65),
                              (-.78, 122.10, 5.23), (.53, 122.10, .68)):
            yield from self.drive(x, z, seconds)
        yield from self.drive(4.16, 122.10, .42, jump=True)
        yield from self.drive(4.16, 122.10, .95)
        if self.f("player_y") < 2:
            raise ValueError("missed the return across the lava gap")
        yield from self.drive(8.91, 122.13, 1.58)
        self.checkpoint("returned with the key to the paddle", ("PADKEYHA",))

    def return_across_paddle(self):
        yield from self.drive(10.29, 122.10, .66)
        previous_x = self.paddle_x()
        deadline = self.t + 5
        while self.t < deadline:
            x = self.paddle_x()
            if x <= 12.33 < previous_x:
                break
            previous_x = x
            yield self.steering(10.29, 122.10, maximum=1.45)
        else:
            raise ValueError("paddle did not reach the return phase")
        yield from self.drive(17.87, 122.13, 2.35, maximum=4.30)
        yield from self.drive(18.24, 122.12, .55)
        yield from self.drive(20.33, 122.12, .38, jump=True)
        yield from self.drive(20.33, 122.12, .79)
        self.checkpoint("carried the key back to the launcher", ("BASHOOT2",))

    def leave_through_north_door(self):
        self.phase = "returning through the unlocked launcher door"
        if self.active("NLINK"):
            raise ValueError("the original key did not unlock the north launcher door")
        for x, z, seconds, jump in ((26.65, 122.42, 2.1, False), (28.05, 114.00, 2.75, False),
                                    (29.75, 109.84, 1.60, False), (31.40, 105.95, 1.45, False),
                                    (32.52, 103.20, .95, True), (32.60, 101.45, .80, False)):
            yield from self.drive(x, z, seconds, jump=jump)
        self.checkpoint("used the reopened original north launcher door", ("BUFTRICK",))

    def play(self):
        yield from super().play()
        yield from self.return_across_lava()
        yield from self.return_across_paddle()
        yield from self.leave_through_north_door()


control = AztecCircusKeyReturn().control
