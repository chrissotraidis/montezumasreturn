"""Reach the lower DUH corridor through ELBOW, FUNNEL and SKALLEY."""

import csv
import json
import math

from fixtures.spikes_key import SpikesKey, verify_key_trace
from fixtures.spikes_return import SpikesReturn


class SpikesLower(SpikesReturn):
    def play(self):
        yield from SpikesKey.play(self)
        yield from self.return_through_hammers()
        yield from self.reach_lower_key_room()
        yield from self.reach_duh()

    def reach_lower_key_room(self):
        self.phase = "take the west branch through ELBOW"
        yield from self.steer((83.62, 22.30), .91)
        yield from self.steer((81.28, 22.31), 1.04)
        self.checkpoint("entered the original ELBOW corridor", ("ELBOW",))
        yield from self.steer((79.15, 22.70), .94)
        for keys in self.steer((77.398, 22.724), 2.6):
            if self.room == "FUNNEL":
                break
            yield keys
        self.checkpoint("dropped into the original FUNNEL", ("FUNNEL",))
        yield from self.steer((74.77, 25.76), 2.08)
        self.checkpoint("landed below the FUNNEL cone")

    def reach_duh(self):
        self.phase = "follow the dry lower FUNNEL perimeter"
        yield from self.steer((74.28, 24.8), .67)
        yield from self.steer((74.30, 18.76), 2.02)
        yield from self.steer((76.22, 17.64), .94)
        yield from self.steer((77.88, 15.84), .97)
        yield from self.steer((79.73, 14.61), .92)
        yield from self.steer((81.15, 14.57), .72)
        self.checkpoint("at the original east FUNNEL portal", ("FUNNEL",))
        yield from self.aim(math.pi / 2)
        yield from self.hold(.11, "up")
        yield from self.steer((84.71, 14.62), 1.15, jump=True, maximum=4.25)
        self.checkpoint("first original SKALLEY landing", ("SKALLEY",))
        if self.f("player_y") < -.5:
            raise ValueError("missed the first SKALLEY ledge")
        for start_x, target_x in ((86.20, 89.68), (91.17, 94.65), (96.13, 99.63)):
            yield from self.steer((start_x, 14.61), .80)
            yield from self.hold(.10, "up")
            yield from self.steer((target_x, 14.61), 1.16, jump=True, maximum=4.25)
            self.checkpoint(f"landed after SKALLEY gap near x={target_x}")
            if self.f("player_y") < -.5:
                raise ValueError("missed an original SKALLEY ledge")
        yield from self.steer((103.46, 14.46), 1.42)
        yield from self.steer((103.58, 18.65), 1.57)
        self.checkpoint("entered the original lower DUH corridor", ("DUH",))


control = SpikesLower().control

def verify_lower_trace(output, end_tick):
    verify_key_trace(output, end_tick)
    path = ("ENDOR", "ELBOW", "FUNNEL", "SKALLEY", "DUH")
    position = 0
    with (output / "campaign.csv").open(newline="") as file:
        for row in csv.DictReader(file):
            if int(row["tick"]) > end_tick:
                break
            if position < len(path) and row["room"] == path[position]:
                position += 1
    if position != len(path):
        raise ValueError("missing the original FUNNEL and lower SKALLEY route")


def verify(output):
    end = json.loads((output / "report.json").read_text())
    if (end["level"] != "t2" or end["room"] != "DUH" or end["replay"] != "0"
            or end["score"] != "4000" or end["lives"] != "3"):
        raise ValueError("did not reach the lower DUH corridor")
    verify_lower_trace(output, int(end["tick"]))
