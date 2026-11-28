"""Ride the original Rat Race rocking plank and collect the flower key."""

import csv
import json
import math

from fixtures.rat_ring import RatRing


class RatConch(RatRing):
    def play(self):
        yield from super().play()
        yield from self.collect_conch()

    def socket_ring(self):
        self.phase = "using RINGER on the original lower socket"
        end = self.t + 3
        while self.t < end and not self.ring_installed():
            yield self.steer(2.02, 8.34)
        if not self.ring_installed():
            raise ValueError("the original ring socket did not activate")
        self.ring_installed_at = self.t
        self.checkpoint("installed the original lower ring and started the rocking plank", ("LOCRICK",))

    def ring_installed(self):
        return any(r["active"] == "1" for r in self.frame.entities.get("RINGKEY", ()))

    def approach_rocking_plank(self):
        for x, z, t in ((2.12, 7.10, .86), (.94, 7.08, .62), (-.81, 7.16, .82), (-1.34, 8.31, .77)):
            yield from self.point(x, z, t)

    def collect_conch(self):
        yield from self.approach_rocking_plank()
        self.checkpoint("at the foot of the original rocking plank", ("LOCRICK",))
        # Jump from the higher LOCRICK lip while the original plank is
        # lowering the east end. It rocks with a 2π-second period.
        end = self.t + 6.4
        while self.t < end:
            phase = (self.t - self.ring_installed_at) % math.tau
            if 1.03 < phase < 1.20:
                break
            yield self.steer(-1.48, 8.31)
        else:
            raise ValueError("missed the original rocking plank phase")
        end = self.t + .89
        while self.t < end:
            yield ["ctrl", *self.steer(-3.12, 8.32)]
        yield from self.hold(.08)
        self.checkpoint("mounted the east end of the original rocking plank", ("KEY1",))
        if self.f("player_y") < -29.65:
            raise ValueError("missed the original rocking plank")
        yield from self.point(-6.21, 8.31, 1.12)
        yield from self.point(-8.76, 8.32, 1.13)
        self.checkpoint("reached the west end of the original rocking plank")

        # The last jump clears the bars only from the rising west end.
        self.phase = "waiting for the rocking plank to rise above the key guards"
        end = self.t + 10
        while self.t < end and self.f("player_y") < -26.25:
            yield self.steer(-8.80, 8.32)
        self.checkpoint("at the high point of the original rocking plank")
        points = self.f("score")
        end = self.t + 1.42
        while self.t < end:
            yield ["ctrl", *self.steer(-12.00, 8.34)]
        yield from self.point(-11.95, 8.34, .78)
        self.phase = "collecting the original CONKEY"
        yield from self.wait_for(lambda: self.f("score") >= points + 1000, 4)
        self.checkpoint("collected the original flower key", ("KEY1",))


def verify(output):
    end = json.loads((output / "report.json").read_text())
    if (end["level"] != "christ" or end["room"] != "KEY1" or end["replay"] != "0" or
            end["level_mode"] != "0" or int(end["lives"]) != 3 or int(end["score"]) != 14100):
        raise ValueError("did not collect the original flower key")
    with (output / "entities.csv").open(newline="") as source:
        if not any(row["id"] == "KEYRAISE" and row["room"] == "KEY1" and row["y"] and
                   float(row["y"]) > -33.1 for row in csv.DictReader(source)):
            raise ValueError("the original flower key did not start the return lift")


control = RatConch().control
