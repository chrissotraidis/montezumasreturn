"""Collect the opening arc, WRITE spiral and four DOME pearls before WATEND."""
from fixtures.dragonfly_opening_arc import DragonflyOpeningArc, ENTITY_NAMES


class DragonflyDomePearls(DragonflyOpeningArc):
    swarm_gap = .58
    dome_jump_window = (.42, .58)

    def cross_dome_bank(self):
        before = int(self.row["treasure"])
        start = self.t
        for keys in self.steer_water(-16.49, -6.63, 2.05):
            if self.dome_jump_window[0] <= self.t - start < self.dome_jump_window[1]:
                keys = [*keys, "ctrl"]
            yield keys
        if int(self.row["treasure"]) != before + 4:
            raise ValueError("missed the four pearls above the DOME shaft")
        self.checkpoint("collected all four DOME pearls", ("DOME",))

    def wait_for_lift(self):
        yield from self.hold(2.5)
        previous = self.lift("RUSTL")
        start = self.t
        while self.t < start + 15:
            height = self.lift("RUSTL")
            if previous > 12.5 >= height:
                return
            previous = height
            yield ()
        raise ValueError("low HICHAIR lift did not descend to the boarding phase")


control = DragonflyDomePearls().control
