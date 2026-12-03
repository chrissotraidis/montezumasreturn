"""Collect the WORKS, TRAP, WELL, HDKEE and SWITCHD side treasures."""
import math

from fixtures.spikes_funnel_pearls import ENTITY_FRAMES, ENTITY_NAMES, SpikesFunnelPearls


class SpikesSidePassages(SpikesFunnelPearls):
    visited_pool = False
    returning_underwater = False

    def return_from_switch(self):
        yield from self.aim(math.pi)
        yield from self.steer((73.81, 32.76), .7)
        yield from self.hold(.08, "up")
        yield from self.steer((73.81, 37.37), 1.2, jump=True, maximum=5.4)
        yield from self.steer((73.81, 37.37), 1.25)
        yield from super().return_from_switch()

    def swim_to(self, x, y, z, duration):
        if (x, y, z) == (29.38, 18.21, -.77) and not self.visited_pool:
            self.visited_pool = True
            # The rising water lets Max jump for the pearl in the far corner.
            for point in ((29.3, 18.1, 3.35), (24.3, 18.4, 5.35), (23.88, 20.8, 6.05),
                          (23.88, 21.3, 6.05), (29.3, 18.1, 3.35), (x, y, z)):
                yield from super().swim_to(*point, 4)
        yield from super().swim_to(x, y, z, duration)

    def steer(self, target, seconds, **options):
        if target == (84.38, 46.67) and self.room == "WELL":
            # Jump diagonally from the key shelf straight into the well.
            yield from self.aim(-math.pi / 4)
            yield from super().steer((86.19, 47.7), 1.5)
            yield from self.wait_for(lambda: self.f("player_z") < 45.7, 2.2, "up", "x")
            yield from self.hold(1.25, "up", "x", "ctrl")
            self.returning_underwater = True
            return
        if self.returning_underwater and target in ((84.40, 43.76), (86.19, 43.60)):
            return
        if target == (148.91, 76.55) and self.room == "SWITCHD":
            yield from self.aim(math.pi / 4)
            yield from super().steer((143.9, 76.55), 1.5)
            yield from self.wait_for(lambda: self.f("player_x") >= 146.43, 2.2, "up", "x")
            yield from self.hold(1.4, "up", "x", "ctrl")
            yield from super().steer((148.8, 76.55), 3)
            return
        yield from super().steer(target, seconds, **options)
        if target == (85.02, 12.2) and self.room == "LILINK":
            yield from self.trap_passage()

    def trap_passage(self):
        for x, duration in ((84.85, .7), (89.85, 2), (92.54, 1.4), (94.54, 1.1), (96.54, 1.1)):
            yield from super().steer((x, 11.69), duration)
        for x in (94.54, 92.54, 90.3, 88.2, 84.85):
            yield from super().steer((x, 11.69), .6, jump=True, maximum=5.1)
            yield from super().steer((x, 11.69), .4)
        # A shifting floor can still have Max on its far side. Hop back
        # along the same passage until he crosses the LILINK doorway.
        for _ in range(30):
            if self.room == "LILINK":
                break
            yield from super().steer((self.f("player_x") - 2, 11.69), .65, jump=True, maximum=5.2)
            yield from super().steer((self.f("player_x") - .45, 11.69), .32)
        yield from super().steer((84.85, 11.69), 2.2)


control = SpikesSidePassages().control
