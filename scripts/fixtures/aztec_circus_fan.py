"""Use the original fan and catwalk to reach Aztec Circus's west key passage.

Use aztec_circus_shaft.py's settings and trace FANZONE* and VZONE.
"""

from fixtures.aztec_circus_shaft import AztecCircusShaft


class AztecCircusFan(AztecCircusShaft):
    def use_fan(self):
        self.phase = "entering the original fan switch corridor"
        # Stop short of the lip. Jump upward before pushing toward it.
        yield from self.drive(48.32, 119.90, 1.12)
        yield from self.hold(.24, "ctrl")
        yield from self.drive(48.32, 117.73, .94)
        if self.f("player_z") > 118.5:
            raise ValueError("did not clear the fan switch corridor lip")
        yield from self.drive(49.87, 116.90, .78)
        for x, z, seconds in ((49.97, 110.91, 3.9), (48.26, 110.93, .82),
                              (48.26, 112.18, .95), (49.96, 110.94, 1.18),
                              (51.72, 110.93, .81), (51.72, 112.18, .95)):
            yield from self.drive(x, z, seconds)
        if not self.active("VZONE"):
            raise ValueError("the two original switches did not activate the vertical fan")
        self.checkpoint("activated the original vertical fan")

        yield from self.drive(49.88, 113.00, .88)
        yield from self.drive(49.90, 122.28, 3.0)
        yield from self.wait_for(lambda: self.f("player_y") > 1.25, 4)
        self.checkpoint("the original fan lifted Max")
        yield from self.drive(44.90, 122.41, 1.58)
        self.checkpoint("returned through the high east doorway", ("BASHOOT2",))

    def cross_catwalk(self):
        self.phase = "crossing the elevated launcher catwalk"
        yield from self.drive(42.58, 122.41, .95)
        yield from self.drive(22.16, 122.42, 6.15)
        if self.f("player_y") < 2:
            raise ValueError("fell from the original elevated catwalk")
        yield from self.drive(18.39, 122.11, 1.28)
        self.checkpoint("entered the west key passage", ("PADKEYHA",))

    def play(self):
        yield from super().play()
        yield from self.use_fan()
        yield from self.cross_catwalk()


control = AztecCircusFan().control
