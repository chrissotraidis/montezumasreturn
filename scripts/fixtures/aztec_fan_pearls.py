"""Cycle the vertical fan through all eight rotating pearls."""
from fixtures.aztec_return_pearls import CircusReturnPearls, ENTITY_NAMES


class CircusFanPearls(CircusReturnPearls):
    def restart_fan(self):
        yield from super().drive(48.32, 119.90, 1.6)
        yield from self.hold(.24, "ctrl")
        for x, z, seconds in ((48.32, 117.73, .94), (49.87, 116.90, .78),
                              (49.97, 110.91, 3.9), (51.72, 110.93, .81),
                              (51.72, 112.18, .95), (49.88, 113., .88)):
            yield from super().drive(x, z, seconds)
            if z == 117.73 and self.f("player_z") > 119:
                # A fan blade can pin Max against the corridor lip. Back up
                # onto the blade and jump across the lip from its surface.
                for _ in range(4):
                    yield from super().drive(48.28, 122.1, 1.3)
                    yield from super().drive(48.30, 121.83, .8)
                    yield from self.hold(.24, "ctrl")
                    yield from super().drive(48.32, 117.73, 1.55)
                    if self.f("player_z") < 119:
                        break
        if not self.active("VZONE"):
            raise ValueError("the right switch did not restart the vertical fan")

    def drive(self, x, z, seconds, **options):
        if self.room == "FANBOUNC" and (x, z, seconds) == (49.90, 122.28, 3.0):
            target = int(self.row["treasure"]) + 8
            for attempt in range(12):
                if int(self.row["treasure"]) == target:
                    break
                # Pass through the east side twice, then ride the west edge.
                yield from super().drive(51.6 if attempt < 2 else 48.78, 121.89, 10)
                yield from self.restart_fan()
            if int(self.row["treasure"]) != target:
                raise ValueError("missed part of the fan pearl ring")
        yield from super().drive(x, z, seconds, **options)


control = CircusFanPearls().control
