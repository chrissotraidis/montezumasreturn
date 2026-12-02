"""Collect all nine flooded pipe pearls en route to the normal Cat Caves exit."""

import math

from fixtures.cat_caves_n64_live import CatCavesLive, ENTITY_NAMES
from fixtures.cat_caves_wind_return import CatCavesWindReturn
from fixtures.dragonfly_write import DragonflyWrite
from fixtures.dragonfly_zing import DragonflyZing


class CatCavesPipePearls(CatCavesLive):
    # The treasure routes reach BALLY later and lower on health; since the
    # authored shaft-entrance camera (ad94519) their launch from 170.48 falls
    # about 0.08 units short of the handle.
    balloon_launch_x = 170.60

    pipe_aim_lead = 0
    pipe_seconds = 24
    velocity = DragonflyZing.velocity

    def pipe_pearls(self):
        return [row for row in self.frame.entities.get("TREASURE", ())
                if row["home_room"] == "CPPIPEZ"]

    def swim_pipe(self):
        # The hatch approach can collect the first pipe pearl before Max levels off.
        if not self.recovered_checkpoint and len(self.pipe_pearls()) != 9:
            raise ValueError("expected nine flooded pipe pearls before entering the hatch")
        yield from super().swim_pipe()

    def cross_flooded_pipe(self):
        pearls = self.pipe_pearls()
        if not pearls and self.recovered_checkpoint:
            yield from super().cross_flooded_pipe()
            return
        deadline = self.t + self.pipe_seconds
        while pearls and self.t < deadline:
            target = min(pearls, key=lambda row: float(row["x"]))
            x, y, z = (float(target[key]) for key in ("x", "y", "z"))
            # A pearl can still be active inside the steering tolerance.
            # Keep applying ordinary swim controls until the pickup registers.
            yield next(DragonflyWrite.swim_to(self, x + self.pipe_aim_lead, y, z, 1, .2, lambda: False))
            pearls = self.pipe_pearls()
        if pearls:
            raise ValueError(f"{len(pearls)} flooded pipe pearls remain")
        self.checkpoint("collected nine pipe pearls", ("CPPIPEZ",))
        yield from self.aim(math.pi / 2)
        yield from super().cross_flooded_pipe()

    def board_south_wind(self):
        # Leave the first moving platform early enough to clear the next lip.
        yield from CatCavesWindReturn.board_south_wind(self, dwell=.82)


control = CatCavesPipePearls().control
