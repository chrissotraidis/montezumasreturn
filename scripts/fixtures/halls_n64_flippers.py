"""Install the Halls cross and cross all four east-branch flippers."""
import math

from fixtures.halls_flippers import HallsFlippers
from fixtures.halls_n64_cross import HallsPortableCross, ENTITY_NAMES

ENTITY_FRAMES = True
NATIVE_MATRIX_ORDER = True


class HallsPortableFlippers(HallsPortableCross, HallsFlippers):
    def steer(self, target, seconds, **options):
        if self.room != "FLIP":
            yield from super().steer(target, seconds, **options)
            return
        # Face along the line of paddles to cover each gap at forward speed.
        options["maximum"] = 5.6
        for keys in super().steer(target, seconds, **options):
            angle = math.remainder(math.pi - self.xyzh()[3], math.tau)
            if abs(angle) > .055:
                keys = [*keys, "right" if angle > 0 else "left"]
            yield keys


control = HallsPortableFlippers().control
