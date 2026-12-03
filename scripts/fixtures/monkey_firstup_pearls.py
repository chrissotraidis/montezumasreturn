"""Collect the three low FIRSTUP pearls on the return from the spearhead route."""
from fixtures.monkey_longpoke_pearls import ENTITY_NAMES, MonkeyLongpokePearls


class MonkeyFirstUpPearls(MonkeyLongpokePearls):
    def cross_firstup_exit_ledge(self):
        for x, z, seconds in ((-18.09, 26.44, 1.35), (-16.63, 26.29, 1.35),
                              (-18.12, 26.07, 1.30)):
            yield from self.drive((x, z), seconds)
        # Climb across the two overlapping lower steps, then back to the
        # west ledge at the height of the APEFACE doorway.
        yield from self.aim(0)
        for target in ((-16.48, 25.12), (-18.15, 26.08), (-18.13, 25.10), (-19.68, 25.49)):
            yield from self.hold(.14)
            yield from self.drive(target, .65, jump=True)
            yield from self.drive(target, .55)


control = MonkeyFirstUpPearls().control
