"""Collect and install the Halls cross from normal DROPIN using controller input."""
import math

from fixtures.halls_cross_return import HallsCrossReturn

ENTITY_FRAMES = True
ENTITY_NAMES = ("SCROSS", "BLZONE")


class HallsPortableCross(HallsCrossReturn):
    def rooter_exit_jump(self):
        if self.mirror:
            return -59.35, -1.19, 5.0
        return super().rooter_exit_jump()

    def aim(self, angle, *args, **kwargs):
        if self.room == "FASTLANE" and angle == -2.624:
            angle = 2.27
        yield from super().aim(angle, *args, **kwargs)

    def steer(self, target, seconds, **options):
        lift_approach = ((-112.96, -208.22), (-115.58, -208.20), (-114.49, -208.09))
        if target == (-110.20, -208.085):
            options["maximum"] = 6.5
        for keys in super().steer(target, seconds, **options):
            if target in lift_approach:
                # Face the cross while boarding so the jump uses forward speed.
                angle = math.remainder(math.pi/2 - self.xyzh()[3], math.tau)
                if abs(angle) > .06:
                    keys = [*keys, "right" if angle > 0 else "left"]
            yield keys


control = HallsPortableCross().control
