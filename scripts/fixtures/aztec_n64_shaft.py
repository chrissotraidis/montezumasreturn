"""Enter the fan room through all three gongs, the guard, roller and Thwack stones."""

from fixtures.aztec_circus_shaft import AztecCircusShaft
from fixtures.aztec_n64_launcher import CircusLauncher, ENTITY_NAMES as LAUNCHER_NAMES


ENTITY_NAMES = (*LAUNCHER_NAMES, "SQGLEN")


class CircusShaft(CircusLauncher, AztecCircusShaft):
    def play(self):
        yield from AztecCircusShaft.play(self)
        yield from self.hold(2.2)


control = CircusShaft().control
