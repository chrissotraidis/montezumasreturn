"""Climb the original reverse spiral and press the far butterfly switch.

Use aztec_circus_key_return.py's feedback settings.
"""

from fixtures.aztec_circus_key_return import AztecCircusKeyReturn


class AztecCircusSpiralReturn(AztecCircusKeyReturn):
    def climb_spiral(self):
        self.phase = "climbing the buffer hallway and spiral on the return"
        for x, z, seconds in ((30.64, 100.96, .92), (29.43, 98.92, 1.08),
                              (30.22, 97.31, .92), (33.01, 95.94, 1.43),
                              (33.01, 94.61, .73), (33.66, 93.56, .80),
                              (34.73, 93.40, .59)):
            yield from self.drive(x, z, seconds)
        for x, z, seconds in ((35.94, 92.97, 1.13), (35.75, 91.15, 1.10),
                              (34.88, 89.71, 1.10), (33.43, 88.65, 1.13),
                              (31.65, 87.85, 1.15)):
            yield from self.drive(x, z, .28, jump=True)
            yield from self.drive(x, z, seconds - .28)
        yield from self.drive(28.65, 87.78, 1.15)
        self.checkpoint("returned to the original butterfly room", ("BFLY",))

    def press_return_butterfly(self):
        self.phase = "pressing the original return butterfly switch"
        deadline = self.t + 2
        while self.t < deadline:
            if not self.active("BFZONE"):
                self.checkpoint("pressed the far butterfly switch", ("BFLY",))
                return
            yield self.steering(26.15, 87.83, maximum=2.85)
        raise ValueError("could not press the original return butterfly switch")

    def play(self):
        yield from super().play()
        yield from self.climb_spiral()
        yield from self.press_return_butterfly()


control = AztecCircusSpiralReturn().control
