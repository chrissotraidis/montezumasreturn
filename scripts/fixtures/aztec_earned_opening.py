"""Play from the Circus opening save earned on the Monkey Madness results map."""
from fixtures.aztec_live_finish import CircusLiveFinish, ENTITY_NAMES


class CircusEarnedOpening(CircusLiveFinish):
    input_start = 0.0

    @property
    def t(self):
        # The retail recording timestamps its first pad inputs from rest.
        return super().t - self.input_start

    def play(self):
        if self.room != "FIVEJUMP" or abs(self.t - .48) > .00001:
            raise ValueError("expected the earned Circus opening save at 0.48 seconds")
        for _ in range(12):
            yield ("left",)
        yield from self.hold(.4)
        self.input_start = self.t
        yield from super().play()


control = CircusEarnedOpening().control
