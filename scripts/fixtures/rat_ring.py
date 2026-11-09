"""Collect and install the original Rat Race CIRCK ring."""

import csv
import json

from fixtures.rat_spindy import RatSpindy


class RatRing(RatSpindy):
    def play(self):
        yield from super().play()
        yield from self.install_ring()

    def install_ring(self):
        # Jump early enough to clear the vertical face of the return bumper.
        yield from self.jump((10.42, 18.83), (10.33, 18.83), (7.19, 18.86), 1.07)
        for x, z, seconds in ((5.60, 18.55, .84), (4.72, 17.91, .82),
                              (4.14, 16.80, .84), (4.01, 14.85, .90)):
            yield from self.point(x, z, seconds)
        self.checkpoint("entered original CIRCK ring chamber", ("CIRCK",))
        for x, z, seconds in ((6.25, 13.30, .95), (5.75, 10.56, 1.10),
                              (3.98, 10.60, .94)):
            yield from self.point(x, z, seconds)
        ring_score = self.f("score")
        yield from self.jump((3.98, 10.78), (3.98, 10.13), (3.98, 8.60), .95)
        if self.f("score") < ring_score + 1000:
            raise ValueError("missed the original floating CIRCK ring")
        self.checkpoint("collected the original floating CIRCK ring")
        yield from self.point(4.10, 8.44, 1.65)
        self.checkpoint("descended through the original lower shaft", ("LOCRICK",))
        yield from self.socket_ring()

    def socket_ring(self):
        yield from self.point(2.02, 8.34, 1.40)
        self.phase = "using RINGER on the original lower socket"
        yield from self.wait_for(lambda: any(r["active"] == "1" for r in self.frame.entities.get("RINGKEY", ())), 4)
        self.checkpoint("installed the original lower ring and started the rocking plank", ("LOCRICK",))


def verify(output):
    end = json.loads((output / "report.json").read_text())
    if (end["level"] != "christ" or end["room"] != "LOCRICK" or end["replay"] != "0" or
            end["level_mode"] != "0" or int(end["lives"]) != 3 or int(end["score"]) != 13100):
        raise ValueError("did not collect and install the original CIRCK ring")
    with (output / "entities.csv").open(newline="") as source:
        if not any(row["id"] == "RINGKEY" and row["active"] == "1" and row["room"] == "LOCRICK"
                   for row in csv.DictReader(source)):
            raise ValueError("the original lower ring socket did not activate")


control = RatRing().control
