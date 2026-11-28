"""Earn entry to the normal Circus hammer arena with the original buttons and wind shaft."""

from fixtures.aztec_circus_finish import AztecCircusFinish
from fixtures.aztec_circus_fling_return import AztecCircusFlingReturn
from fixtures.aztec_n64_west_key import CircusWestKey, ENTITY_NAMES as KEY_NAMES


ENTITY_NAMES = (*KEY_NAMES, "ZHBUTT", "UP", "KINGG", "KGHAM", "KGBUT0S", "KGBUT1S",
                "KG0", "KG1")


class CircusArena(CircusWestKey, AztecCircusFinish):
    def bounce_up_slope(self):
        # Hold toward the wall until its bumper throws Max backward. Jump
        # off the return slope where the middle yellow pad is within reach.
        yield from self.wait_for(lambda: self.f("player_z") > 35.5, 8, "x")
        yield from self.wait_for(lambda: self.player_velocity("z") < -10, 1.2, "x")
        yield from self.wait_for(lambda: self.f("player_z") < 29.8, 1.5)
        yield from self.wait_for(lambda: self.player_velocity("y") > 9, 1, "ctrl")

    def reach_arena(self):
        yield from AztecCircusFlingReturn.play(self)
        yield from self.swing_hall()
        yield from self.open_wind_shaft()
        yield from self.enter_arena()

    def play(self):
        yield from self.reach_arena()
        yield from self.hold(.2)


control = CircusArena().control
