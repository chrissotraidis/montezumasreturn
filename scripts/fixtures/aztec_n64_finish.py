"""Finish normal Aztec Circus from the first room using its original hammer switches."""

from fixtures.aztec_n64_arena import CircusArena, ENTITY_NAMES


class CircusFinish(CircusArena):
    def play(self):
        yield from self.reach_arena()
        yield from self.hold(.15)
        yield from self.fight_king()
        yield from self.wait_for(lambda: self.row["state"] == "4", 12)


control = CircusFinish().control
