"""Trace the pearl ring on repeated trips through the original FUNNEL bumper."""
import math

from fixtures.spikes_well_pearls import ENTITY_FRAMES, ENTITY_NAMES, SpikesWellPearls


class SpikesFunnelPearls(SpikesWellPearls):
    def steer(self, target, seconds, **options):
        if target != (74.68, 22.72) or self.room != "FUNNEL":
            yield from super().steer(target, seconds, **options)
            return
        # Walk out from the center and drop through the hole from a new
        # direction each time. The bumper sends Max back to the upper lip.
        for index in range(16):
            angle = math.tau * index / 16
            dx, dz = math.cos(angle), math.sin(angle)
            for radius, duration in ((3.6, 1.6), (1.85, 1.1), (.35, 1.1), (1.85, 1.6), (3.6, 1.7)):
                point = (77.47 + dx * radius, 22.82 + dz * radius)
                yield from super().steer(point, duration)
        yield from super().steer((79.53, 22.72), 1.25)


control = SpikesFunnelPearls().control
