"""Cross the original Aztec Circus Thwack stones into the fan room.

Use aztec_circus_roller.py's feedback settings.
"""

from fixtures.aztec_circus_roller import AztecCircusRoller


class AztecCircusShaft(AztecCircusRoller):
    def cross_thwack(self):
        self.phase = "blade hall and upper Thwack stones"
        for x, z, seconds in ((56.12, 128.25, .62), (56.19, 133.80, 1.83),
                              (56.64, 135.19, .76), (59.98, 135.19, 1.18),
                              (63.19, 135.21, 1.15), (63.19, 134.21, .65)):
            yield from self.drive(x, z, seconds)
        self.checkpoint("reached the shelf above Thwack's lower floor", ("THWACK",))
        for x, z, target_x, target_z, seconds in ((63.19, 134.21, 63.19, 131.46, 1.18),
                                                (63.01, 131.10, 61.38, 128.98, 1.13),
                                                (61.56, 128.72, 63.19, 126.72, 1.13)):
            yield from self.drive(x, z, .44, maximum=1.6)
            yield from self.drive(target_x, target_z, .28, jump=True)
            yield from self.drive(target_x, target_z, seconds - .28)
            if self.f("player_y") < 8.50:
                raise ValueError("missed an original upper Thwack stone")
            self.checkpoint("landed on an original Thwack stone", ("THWACK",))
        yield from self.drive(63.19, 126.38, .50, maximum=1.55)
        yield from self.drive(63.19, 122.17, .45, jump=True)
        yield from self.drive(63.19, 122.17, 1.17)
        yield from self.drive(49.99, 122.16, 4.4)
        self.checkpoint("descended through the original shaft to the fan room", ("FANBOUNC",))

    def play(self):
        yield from super().play()
        yield from self.cross_thwack()


control = AztecCircusShaft().control
