"""Collect the WELL shelf and BEACH deck on one ordinary Spikes clear."""

from fixtures.spikes_escape_pearls import ENTITY_FRAMES, ENTITY_NAMES, SpikesEscapePearls


class SpikesWellPearls(SpikesEscapePearls):
    def return_from_well(self):
        for x, z, seconds in ((89.35, 46.5, 1.5), (89.35, 39.1, 3.4), (89.65, 38.78, 1)):
            yield from self.steer((x, z), seconds)
        for x in (89.67, 88.67, 87.67, 86.67, 85.67, 84.67, 83.17):
            yield from self.steer((x, 38.76), .58, jump=True)
            yield from self.steer((x, 38.76), .51)
        for x, z, seconds in ((83.55, 43.65, 2), (84.41, 46.67, 1.5), (86.60, 46.94, 1.45)):
            yield from self.steer((x, z), .38, jump=True)
            yield from self.steer((x, z), seconds)
        yield from super().return_from_well()

    def leave_maze(self):
        yield from super().leave_maze()
        # The brass ring survives the checkpoint respawn. Retrace the passage
        # past the skull to reach the BEACH deck with the ring still in hand.
        for z in (-19.55, -22.85, -20.0):
            yield from self.steer((59.73, z), 2.2)
        for _ in range(12):
            yield from self.steer((59.73, -26.0), 3.1)
            yield from self.steer((59.73, -16.8), 3.1)
        raise ValueError("missed the BEACH checkpoint return")


control = SpikesWellPearls().control
