"""Finish the normal Halls route with the live controller's 16 ms clock."""
from fixtures.halls_n64_complete import HallsPortableComplete, ENTITY_FRAMES, ENTITY_NAMES, NATIVE_MATRIX_ORDER
from fixtures.halls_north_return import HallsNorthReturn


class HallsLiveFinish(HallsPortableComplete):
    def rooter_exit_jump(self):
        if self.mirror:
            return -59.0, -.85, 5.8
        return super().rooter_exit_jump()

    def steer(self, target, seconds, **options):
        for keys in super().steer(target, seconds, **options):
            if (self.room == "RAMPUP" and -193 < self.f("player_z") < -192
                    and 30.5 < self.f("player_x") < 37.6 and 37 < target[0] < 39):
                # Hold forward up the third ramp and across its gap.
                keys = ["up", "ctrl"] if "ctrl" in keys else ["up"]
            yield keys

    def reverse_rings(self):
        yield from self.hold(.45)
        yield from HallsNorthReturn.reverse_rings(self)


control = HallsLiveFinish().control
