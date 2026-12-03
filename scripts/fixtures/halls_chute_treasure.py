"""Clear Halls with the Crepe crest, Skiing slope and Falling shaft column."""
from fixtures.halls_live_finish import (
    ENTITY_FRAMES, ENTITY_NAMES, NATIVE_MATRIX_ORDER, HallsLiveFinish,
)


class HallsChuteTreasure(HallsLiveFinish):
    def leave_upper_crepe_floor(self):
        # The crest is just higher than standing pickup range. Release jump
        # between hops to reach the entire row on the return trip.
        for z in (-152.55, -160.55, -156.55):
            end = self.t + 3.3
            while self.t < end and abs(self.f("player_z") - z) + abs(self.f("player_x") - 46.46) > .12:
                yield from self.steer((46.46, z), .09, jump=self.t % .80 < .52)
        self.checkpoint("upper Crepe treasure sweep")
        yield from super().leave_upper_crepe_floor()

    def ride_ski_jump(self):
        # Brake at the lip until Max drops into the first three coins.
        deadline = self.t + 5
        while self.f("player_y") > 37.5 and self.t < deadline:
            yield from self.steer((8.02, -136.1), .01, maximum=2)
        deadline = self.t + 15
        while self.f("player_z") > -158.8 and self.t < deadline:
            yield ("z",)
        yield from self.hold(.18, "z", "ctrl")
        yield from self.hold(2.05, "z")

    def collect_return_melons(self):
        # Keep the cubes on the direct route past the rotating bridge.
        yield from self.hold(.02)

    def descend_east_shaft(self):
        # Jump toward the column, then brake over it through the fall.
        yield from self.steer((8.03, -199.73), .35, jump=True, maximum=6)
        yield from self.steer((8.03, -199.73), 2.6, maximum=6)
        yield from self.steer((6.24, -199.73), 2.1, jump=True)
        yield from self.steer((6.24, -203.09), 2.4)
        yield from self.steer((6.30, -203.09), 2.12)
        yield from self.steer((5.12, -203.09), .91)


control = HallsChuteTreasure().control
