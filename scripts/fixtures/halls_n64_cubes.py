"""Collect the east and north cubes from normal Halls entry."""
import math

from fixtures.halls_n64_flippers import HallsPortableFlippers
from fixtures.halls_north_cube import HallsNorthCube

ENTITY_FRAMES = True
NATIVE_MATRIX_ORDER = True
ENTITY_NAMES = ("SCROSS", "BLZONE", "SLIMC1", "SLIMC2", "KILLAR", "KILLMASK", "RINGER",
                "CONNIE", "GEERP", "GEERP2", "UNDIARCH", "UNDENT", "CUBPLAT")


class HallsPortableCubes(HallsPortableFlippers, HallsNorthCube):
    def steer(self, target, seconds, **options):
        if self.room != "CREPE":
            yield from super().steer(target, seconds, **options)
            return
        for keys in super().steer(target, seconds, **options):
            x, y, z, yaw = self.xyzh()
            enemy = self.enemy("SLIMC1" if y < 32 else "SLIMC2")
            if enemy:
                dx, dz = float(enemy["x"]) - x, float(enemy["z"]) - z
                angle = math.remainder(math.atan2(dx, -dz) - yaw, math.tau)
                if abs(angle) > .09:
                    keys = [*keys, "right" if angle > 0 else "left"]
                if abs(angle) < .65 and math.hypot(dx, dz) < 2.3 and self.t % .30 < .15:
                    keys = [*keys, "shift"]
            yield keys

    def ski_slope(self):
        yield from self.aim(math.pi / 2)
        yield from super().ski_slope()


control = HallsPortableCubes().control
