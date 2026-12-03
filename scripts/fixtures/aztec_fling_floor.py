"""Gather the four Fling pit treasures before taking the return jet."""
from fixtures.aztec_header_pearls import CircusHeaderPearls, ENTITY_NAMES


class CircusFlingFloor(CircusHeaderPearls):
    def drive(self, x, z, seconds, **options):
        if (x, z) == (13.43, 10.76) and self.room == "FLING" and self.phase == "using the original Fling recovery jet":
            initial = int(self.row["treasure"])
            for tx, tz, duration in ((25.49, 20.96, 4.6), (26.45, 21.83, 1.1),
                                     (27.23, 20.96, 1.1), (26.45, 20.09, 1.1),
                                     (20, 15.52, 3.5), (18.73, 11.07, 1.9)):
                yield from super().drive(tx, tz, duration, **options)
            if int(self.row["treasure"]) != initial + 4:
                raise ValueError("missed a Fling pit treasure")
            yield from self.hold(.1)
        yield from super().drive(x, z, seconds, **options)


control = CircusFlingFloor().control
