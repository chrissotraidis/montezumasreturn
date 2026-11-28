"""Earn three spearheads and climb the nine cannon decks from normal entry."""

from fixtures.monkey_cannon import MonkeyCannonRoute
from fixtures.monkey_n64_spearheads import MonkeyPortableSpearheads
from fixtures.monkey_return_lava import MonkeyApeKey

ENTITY_NAMES = ("TARB", "TLIZ1", "TLIZ2", "SPHEAD1", "SPHEAD2", "SPHEAD3", "SPDOOR")


class MonkeyCannonClimb(MonkeyPortableSpearheads, MonkeyApeKey, MonkeyCannonRoute):
    def cross_west_lift(self):
        # Step off when the west lift brings Max level with the HUBEAST opening.
        for keys in self.drive((16.09, 30.20), 15):
            if self.room == "HUBEAST":
                yield from self.drive((16.09, 30.20), .65)
                return
            yield keys
        raise ValueError("missed the west lift return to HUBEAST")

    def play(self):
        yield from super().play()
        yield from self.reach_tooth_room()


control = MonkeyCannonClimb().control
