"""Earn the normal Circus west key and spend it to reach Swing Hall."""

import math

from fixtures.aztec_circus_fling_return import AztecCircusFlingReturn
from fixtures.aztec_n64_launcher import CircusLauncher
from fixtures.aztec_n64_shaft import ENTITY_NAMES as SHAFT_NAMES

ENTITY_NAMES = (*SHAFT_NAMES, "FAN", "VZONE", "LAGLEN", "GCAGE", "HIGLEN", "NLINK",
                "BFLIES", "SWMASK")


class CircusWestKey(CircusLauncher, AztecCircusFlingReturn):
    def lower_cage(self):
        lives = int(self.row["lives"])
        for keys in super().lower_cage():
            if int(self.row["lives"]) < lives:
                # The portable fight can cost a hat before the native combat
                # loop starts. Draw the guard across the gap from the flag.
                self.checkpoint("returned to the lava bridge flag", ("LAVA",))
                yield from self.drive(5.4, 122.12, 1)
                yield from self.drive(7, 122.12, 2)
                yield from self.wait_for(lambda: self.cage_y() < .59, 18)
                yield from self.hold(3.2)
                yield from self.drive(4.04, 122.10, 1.1)
                yield from self.cross_lava_gap_from_east()
                return
            yield keys

    def ride_return_rope(self):
        yield from self.aim(math.pi / 2)
        yield from super().ride_return_rope()

    def reach_swing_hall(self):
        yield from AztecCircusFlingReturn.play(self)
        yield from self.drive(24.86, 22.95, .53)
        self.checkpoint("entered Swing Hall through the original key gate", ("SWINGHAL",))

    def play(self):
        yield from self.reach_swing_hall()
        yield from self.hold(.1)


control = CircusWestKey().control
