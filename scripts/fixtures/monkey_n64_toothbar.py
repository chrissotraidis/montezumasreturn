"""Carry the earned arrow over the five tower lifts and install it in TOOTHBAR."""

from fixtures.monkey_n64_arrow import MonkeyPortableGuards
from fixtures.monkey_toothbar import MonkeyToothbar

ENTITY_NAMES = ("TARB", "TLIZ1", "TLIZ2")


class MonkeyTowerTransfer(MonkeyPortableGuards):
    def steer_water(self, x, z, *args, **kwargs):
        if self.room == "UPTRI" and (x, z) == (-17.46, 6.13):
            # Let the central moving block clear the line to the second lift.
            yield from self.hold(.7)
        yield from super().steer_water(x, z, *args, **kwargs)


class MonkeySocket(MonkeyTowerTransfer, MonkeyToothbar):
    def play(self):
        yield from super().play()
        yield from self.hold(2.2)  # Record the activated socket and its audio.


control = MonkeySocket().control
