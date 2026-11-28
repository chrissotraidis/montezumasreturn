"""Reach the Circus ball launcher after crossing the swings and butterfly bridge."""

from fixtures.aztec_circus_launcher import AztecCircusLauncher
from fixtures.aztec_n64_long_rope import CircusLongRope, ENTITY_NAMES as PAD_NAMES

ENTITY_NAMES = (*PAD_NAMES, "BFZONE")


class CircusButterfly(CircusLongRope, AztecCircusLauncher):
    def hint(self, offset=0):
        # Brake over the near edge of the third swing so its rising deck
        # catches Max before the original recording resumes forward movement.
        if self.phase == "landed on the second arm swing" and 232 < self.t - offset < 234:
            return self.steering(33.33, 50.30)
        return super().hint(offset)

    def play(self):
        yield from self.reach_drop_hall()
        yield from self.cross_swings()
        yield from self.butterfly()
        yield from self.hold(.3)


control = CircusButterfly().control
