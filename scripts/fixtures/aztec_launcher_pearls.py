"""Jump through the rotating launcher ring after bringing back the west key."""
from fixtures.aztec_opening_pearls import CircusOpeningPearls, ENTITY_NAMES


class CircusLauncherPearls(CircusOpeningPearls):
    def leave_through_north_door(self):
        initial = int(self.row["treasure"])
        yield from self.drive(32.61, 122.38, 4.0)
        for _ in range(12):
            yield from self.drive(32.61, 122.38, .26, jump=True)
            yield from self.drive(32.61, 122.38, .65)
            if int(self.row["treasure"]) == initial + 16:
                break
        else:
            raise ValueError("missed a launcher ring pearl")
        yield from self.drive(26.65, 122.42, 2.0)
        yield from self.hold(1.20)
        yield from super().leave_through_north_door()


control = CircusLauncherPearls().control
