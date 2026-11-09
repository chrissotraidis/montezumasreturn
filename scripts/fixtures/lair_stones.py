"""Cross the original CONNIE lava stones to the south hallway.

Use the same telemetry settings as lair_bouncers.py.
"""

import json
import math

from fixtures.lair_boss import LairBoss
from fixtures.lair_bouncers import LairBouncers


class LairStones(LairBouncers):
    # Each pair is a point just inside the original source and target meshes.
    SPANS = (
        ((-49.0, 96.0), (-49.0, 97.0)),
        ((-49.2, 99.0), (-52.2, 99.2)),
        ((-52.8, 101.2), (-50.8, 104.0)),
        ((-50.8, 106.0), (-53.8, 106.6)),
        ((-55.8, 107.2), (-57.4, 110.0)),
        ((-52.8, 113.4), (-50.4, 115.4)),
        ((-48.4, 118.8), (-46.6, 120.6)),
        ((-46.0, 123.0), (-46.6, 124.6)),
        ((-47.2, 126.2), (-47.2, 128.2)),
    )

    def play(self):
        yield from super().play()
        for number, (launch, land) in enumerate(self.SPANS, 1):
            yield from self.jump_stone(number, launch, land)
        yield from self.exact(-47.8, 131.1, 1.75)
        self.checkpoint("entered the lower south hallway", ("LOWHOPT",))

    def jump_stone(self, number, launch, land):
        lx, lz = launch
        tx, tz = land
        span = math.dist(launch, land)
        dx, dz = (tx - lx) / span, (tz - lz) / span
        run_x, run_z = lx - .55 * dx, lz - .55 * dz
        self.phase = f"lining up original stone jump {number}"
        distance = math.hypot(run_x - self.f("player_x"), run_z - self.f("player_z"))
        end = self.t + distance / 2.9 + .45
        while self.t < end:
            yield LairBoss.steer(self, run_x, run_z)
        self.phase = f"jumping to original stone {number}"
        end = self.t + 1.05
        while self.t < end and (self.f("player_x") - lx) * dx + (self.f("player_z") - lz) * dz < -.05:
            yield LairBoss.steer(self, tx, tz)
        end = self.t + 1.12
        while self.t < end:
            yield ["ctrl", *LairBoss.steer(self, tx, tz)]
        yield from self.hold(.095)
        self.checkpoint(f"landed original stone jump {number}", ("CONNIE",))
        if self.f("player_y") < 30 or math.hypot(tx - self.f("player_x"), tz - self.f("player_z")) > .9:
            raise ValueError(f"missed original CONNIE stone {number}")


def verify(output):
    row = json.loads((output / "report.json").read_text())
    if (row["room"] != "LOWHOPT" or row["replay"] != "0" or row["level_mode"] != "0" or
            int(row["lives"]) != 3 or int(row["score"]) != 11200 or float(row["health"]) < .99):
        raise ValueError("did not cross the original lava stones and enter LOWHOPT with three lives")


control = LairStones().control
