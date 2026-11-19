"""Cross the south DUH hammer and the four original SKALLEY2 gaps."""

import csv
import json
import math

from fixtures.spikes_well import SpikesWell, verify_well_trace


class SpikesSouth(SpikesWell):
    def play(self):
        yield from super().play()
        yield from self.south_gap_route()

    def south_gap_route(self):
        yield from self.steer((99.44, 34.60), 1.45)
        yield from self.steer((99.44, 40.23), 1.9)
        self.checkpoint("at the lower DUH trap plate")
        yield from self.hold(.13, "ctrl")
        yield from self.steer((99.44, 42.76), 1.22, jump=True)
        self.checkpoint("jumped past the lower DUH hammer")
        yield from self.steer((99.44, 49.63), 2.25)
        self.checkpoint("entered the south SKALLEY2 corridor", ("SKALLEY2",))
        yield from self.steer((98.48, 51.56), .88)
        yield from self.steer((96.94, 52.59), .89)
        yield from self.steer((95.57, 52.57), .72)
        self.checkpoint("at the first SKALLEY2 gap")
        yield from self.aim(-math.pi / 2)
        # All three wedges keep running while Max waits on the safe approach.
        yield from self.wait_south_wedges()
        for index, (start, target) in enumerate(
            ((95.57, 92.02), (90.61, 87.06), (85.65, 82.10), (80.68, 77.16)), start=1
        ):
            if index > 1:
                yield from self.steer((start, 52.56), .81)
            yield from self.hold(.10, "up")
            yield from self.steer((target, 52.56), 1.16, jump=True, maximum=4.25)
            self.checkpoint(f"landed after original SKALLEY2 gap {index}")
            if self.f("player_y") < -2.55:
                raise ValueError("missed an original SKALLEY2 landing")
        self.checkpoint("entered BOOJUMP from the east", ("BOOJUMP",))

    def wait_south_wedges(self):
        yield from self.hold(2.30)

control = SpikesSouth().control


def verify_south_trace(output, end_tick):
    verify_well_trace(output, end_tick)
    landings = (92.08, 87.11, 82.15)
    seen = set()
    with (output / "campaign.csv").open(newline="") as file:
        for row in csv.DictReader(file):
            if int(row["tick"]) > end_tick:
                break
            if row["room"] == "SKALLEY2" and -1.9 < float(row["player_y"]) < -1.7:
                seen.update(x for x in landings if abs(float(row["player_x"]) - x) < .25)
    if seen != set(landings):
        raise ValueError("missing one or more original south spike ledges")


def verify(output):
    end = json.loads((output / "report.json").read_text())
    if (end["level"] != "t2" or end["room"] != "BOOJUMP" or end["replay"] != "0"
            or end["score"] != "6000" or end["lives"] != "3"):
        raise ValueError("did not cross the original south spike ledges into BOOJUMP")
    verify_south_trace(output, int(end["tick"]))
