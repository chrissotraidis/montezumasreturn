"""Reach the Rat Race lift from WELCOME and lower it with the first weight."""
from fixtures.rat_lift import RatLift

ENTITY_FRAMES = True
ENTITY_NAMES = ("LEAF0", "LEAF1", "LEAF2", "PDPUSHA", "PDPUSHB", "PULV2", "PDBUTT2")


class RatPortableOpening:
    corridor_wait = 1.20
    def cross_leaves(self):
        # Let the second leaf travel toward the first before starting across.
        yield from self.hold(3.08)
        yield from super().cross_leaves()

    def jump(self, run, takeoff, land, duration=1.13):
        if land != (97.94, -29.35):
            yield from super().jump(run, takeoff, land, duration)
            return
        # Continue from the second ramp while still on its collision surface.
        end = self.t + .18
        while self.t < end:
            yield self.steer(*land)
        end = self.t + 1.05
        while self.t < end:
            yield ["ctrl", *self.steer(*land)]

    def point(self, x, z, seconds):
        if self.room != "WELCOME" or (x, z) != (62.2, -15.16):
            yield from super().point(x, z, seconds)
            return
        start = self.t
        while self.t < start + seconds:
            keys = self.steer(x, z)
            if (self.t - start) % .85 < .5:
                keys.append("ctrl")
            yield keys


class RatPortable(RatPortableOpening, RatLift):
    def ride_vator(self):
        yield from self.lower_vator()
        self.checkpoint("lowered the Rat Race lift from normal entry", ("VATOR",))


control = RatPortable().control
