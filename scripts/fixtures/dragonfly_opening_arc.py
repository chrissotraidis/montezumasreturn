"""Catch all eight opening pearls, collect the WRITE stack and reach WATEND."""
from fixtures.dragonfly_write_pearls import DragonflyWritePearls, ENTITY_NAMES


class DragonflyOpeningArc(DragonflyWritePearls):
    opening_pearls = 8
    zing_alignment = .016
    lift_delay = 3.5
    swarm_gap = .85

    def opening_drop(self):
        for keys in super().opening_drop():
            yield ("up",) if 160 <= int(self.row["tick"]) < 230 else keys


control = DragonflyOpeningArc().control
