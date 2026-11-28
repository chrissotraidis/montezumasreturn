"""Drive the portable normal Rat Race along the native campaign route."""
from dataclasses import replace

from fixtures.rat_complete import RatComplete
from fixtures.rat_n64_lift_entry import ENTITY_NAMES as LIFT_ENTITIES, RatPortableOpening

ENTITY_FRAMES = True
ENTITY_NAMES = (*LIFT_ENTITIES, "ATEKEY")


class RatPortable(RatPortableOpening, RatComplete):
    def point(self, x, z, seconds):
        if self.room == "VATOR" and (x, z) == (127.75, -21.85):
            # On this approach the second ball rests farther north. Go around
            # the lift cage and roll the ball south to the original angled wall.
            yield from super().point(127.3, -21.85, 2.4)
            bx, bz = self.ball("PDPUSHB")
            yield from super().point(bx - 1.7, bz - 1.35, 2.0)
            yield from super().point(bx, bz - 1.35, 1.1)
            yield from self.push_ball("PDPUSHB", "z", -20.50, bx)
        yield from super().point(x, z, seconds)


route = RatPortable()


def control(frame):
    if frame.campaign and frame.campaign["rope_horizontal"] == "1":
        frame = replace(frame, campaign={**frame.campaign, "locomotion": "5"})
    return route.control(frame)
