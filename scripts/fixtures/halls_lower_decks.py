"""Collect the FLIP floor, WHEELS shelf, ROUND divider and FALLING shaft pearls."""

from fixtures.halls_moving_deck_treasure import (
    ENTITY_FRAMES,
    ENTITY_NAMES,
    NATIVE_MATRIX_ORDER,
    HallsMovingDeckTreasure,
)


class HallsLowerDecks(HallsMovingDeckTreasure):
    def collect_flipper_floor(self):
        for x, z, seconds in (
            (63.86, -192.46, 1.45),
            (63.86, -189.65, 1.24),
            (66.2, -181.1, 3.6),
            (66.2, -184.25, 1.15),
            (63.83, -184.25, 1.1),
            (63.83, -186.25, 1.1),
            (61.83, -188.25, 1.6),
            (65.83, -188.25, 1.8),
            (66.05, -181.3, 3.1),
            (65.0, -180.8, 0.85),
            (66.1, -176.0, 2.5),
            (64.8, -175.6, 0.8),
            (64.8, -172.7, 1.4),
            (65.05, -171.7, 0.6),
        ):
            yield from self.steer((x, z), seconds)
        yield from self.steer((66.25, -171.0), 0.65, jump=True)
        yield from self.steer((66.25, -171.0), 0.7)
        yield from self.steer((66.25, -180.85), 4)

        self.checkpoint("climbed the flipper side ramp")
        yield from self.steer((66.05, -184.6), 0.41, jump=True)
        yield from self.steer((66.05, -184.6), 1.15)
        self.checkpoint("returned to flipper launch shelf")

    def cross_flippers(self):
        yield from self.collect_flipper_floor()
        yield from super().cross_flippers()

    def collect_wheel_shelf(self):
        for x, z, seconds in (
            (29, -149.4, 1.7),
            (29, -121, 9),
            (29.03, -119.68, 2),
            (31.03, -119.68, 1.4),
            (27.03, -119.68, 2.2),
            (30, -121, 1.5),
            (30, -147.7, 9),
        ):
            if z == -119.68:
                yield from self.steer((x, z), 0.38, jump=True)
            yield from self.steer((x, z), seconds)
            self.checkpoint("wheel floor")
        yield from self.steer((30, -149.3), 0.5, jump=True)
        yield from self.steer((30, -149.3), 1.2)
        self.checkpoint("wheel entrance shelf")
        yield from self.steer((26.12, -149.55), 1.8)

    def board_first_wheel(self):
        yield from self.collect_wheel_shelf()
        yield from super().board_first_wheel()

    def curved_tunnel(self):
        while self.f("player_x") > 22.80:
            yield from self.steer((19.77, -117.54), 0.008)
        yield from self.steer((19.77, -117.54), 0.4, jump=True)
        yield from self.steer((19.77, -117.54), 0.95)
        yield from self.steer((22.70, -117.54), 1.25)
        yield from self.steer((22.87, -117.54), 0.8)
        yield from super().curved_tunnel()
        yield from self.steer((8.25, -117.54), 1.05)
        while self.f("player_x") < 10.25:
            yield from self.steer((13.44, -117.54), 0.008)
        yield from self.steer((13.44, -117.54), 0.5, jump=True)
        yield from self.steer((13.44, -117.54), 1.0)
        self.checkpoint("west round gem")
        yield from self.steer((13.44, -117.54), 0.4, jump=True)
        yield from self.steer((13.44, -117.54), 0.65)
        yield from self.steer((10.12, -117.54), 1.4)
        self.checkpoint("return to exit")
        if self.room != "TSQ":
            yield from self.steer((15.0, -117.54), 2)
            yield from super().curved_tunnel()

    def descend_east_shaft(self):
        yield from self.steer((8.03, -199.73), 0.35, jump=True, maximum=6)
        yield from self.steer((8.03, -199.73), 2.6, maximum=6)
        for x, z in (
            (9.67, -199.73),
            (9.67, -195.73),
            (9.67, -203.73),
            (8.03, -199.73),
        ):
            yield from self.steer((x, z), 1.55, jump=True, maximum=4)
            yield from self.steer((x, z), 0.25)
            self.checkpoint("falling row")
        yield from self.steer((6.24, -199.73), 2.1, jump=True)
        yield from self.steer((6.24, -203.09), 2.4)
        yield from self.steer((6.30, -203.09), 2.12)
        yield from self.steer((5.12, -203.09), 0.91)

    def enter_ring(self):
        yield from super().enter_ring()
        yield from self.steer((-1.30, -208.35), 0.5)


control = HallsLowerDecks().control
