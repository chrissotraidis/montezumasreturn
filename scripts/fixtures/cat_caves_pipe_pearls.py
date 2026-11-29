"""Collect all nine flooded pipe pearls en route to the normal Cat Caves exit."""

import math

from fixtures.cat_caves_n64_live import CatCavesLive, ENTITY_NAMES
from fixtures.cat_caves_wind_return import CatCavesWindReturn
from fixtures.dragonfly_write import DragonflyWrite
from fixtures.dragonfly_zing import DragonflyZing


class CatCavesPipePearls(CatCavesLive):
    pipe_aim_lead = 0
    pipe_seconds = 24
    velocity = DragonflyZing.velocity

    def pipe_pearls(self):
        return [row for row in self.frame.entities.get("TREASURE", ())
                if row["home_room"] == "CPPIPEZ"]

    def cross_flooded_pipe(self):
        pearls = self.pipe_pearls()
        if not pearls and self.recovered_checkpoint:
            yield from super().cross_flooded_pipe()
            return
        if len(pearls) != 9:
            raise ValueError(f"expected nine pipe pearls at entry, found {len(pearls)}")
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
