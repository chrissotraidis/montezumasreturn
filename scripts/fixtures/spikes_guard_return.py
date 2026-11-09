"""Return over the original BOOJUMP pads and south spike gaps after opening the bars."""

import csv
import json
import math

from fixtures.spikes_guard_switch import SpikesGuardSwitch, verify_guard_switch_trace


class SpikesGuardReturn(SpikesGuardSwitch):
    def play(self):
        yield from super().play()
        yield from self.return_from_switch()

    def return_from_switch(self):
        yield from self.steer((73.81, 39.39), 2.65)
        self.checkpoint("returned down the steps to BOOJUMP", ("BOOJUMP",))
        yield from self.aim(math.pi)
        yield from self.hold(.11, "up")
        self.phase = "jump south onto the first pad on the return"
        start = self.t
        launched = False
        while self.t < start + 3:
            actor = self.frame.entities["PLAYER"][0]
            if float(actor["vz"]) > 7 and float(actor["vy"]) > 5:
                launched = True
                break
            if self.f("player_y") < -6.9:
                raise ValueError("fell below the north rotating pad")
            yield from self.steer((73.80, 42.29), .026, jump=self.t < start + .78, maximum=4.25)
        self.checkpoint("reached the north rotating pad heading south")
        if launched:
            self.phase = "steer the bumper launch onto the south shelf"
            yield from self.steer((73.80, 47.89), 2.12)
        else:
            self.phase = "jump south from the north rotating pad"
            yield from self.wait_for(lambda: self.f("player_z") > 42.81, .85, "up")
            yield from self.wait_for(lambda: self.f("player_z") > 47.43, 2.5, "up", "ctrl")
            yield from self.steer((73.80, 47.89), .45)
        self.checkpoint("back on the south BOOJUMP ledge")
        if not 47.10 < self.f("player_z") < 50.7 or self.f("player_y") < -4.9:
            raise ValueError("missed the south BOOJUMP ledge")
        yield from self.steer((73.80, 48.79), .76)
        yield from self.steer((75.13, 51.42), 1.22)
        yield from self.steer((76.41, 52.83), .88)
        yield from self.steer((77.21, 52.55), .60)
        self.checkpoint("back at the east BOOJUMP exit lip")
        yield from self.aim(math.pi / 2)
        self.phase = "time the first south spike on the return"
        prior = self.wedge_height()
        end = self.t + 7
        while self.t < end:
            height = self.wedge_height()
            if 4.22 < height < 4.70 and height < prior:
                break
            prior = height
            yield ()
        else:
            raise ValueError("return spike did not fall through the start window")
        self.checkpoint("start reverse SKALLEY2 gap jumps")
        for index, (start, target) in enumerate(
            ((77.21, 80.74), (82.17, 85.71), (87.13, 90.67), (92.10, 95.64)), start=1
        ):
            if index > 1:
                yield from self.steer((start, 52.55), .81)
            yield from self.hold(.10, "up")
            yield from self.steer((target, 52.55), 1.16, jump=True, maximum=4.25)
            self.checkpoint(f"landed after reverse SKALLEY2 gap {index}")
            if self.f("player_y") < -2.55:
                raise ValueError("missed a reverse SKALLEY2 landing")

    def wedge_height(self):
        return next(float(e["y"]) for e in self.frame.entities.get("", ())
                    if e["home_room"] == "SKALLEY2" and e["x"] and e["y"]
                    and abs(float(e["x"]) - 81.397316) < .012)



control = SpikesGuardReturn().control


def verify_guard_return_trace(output, end_tick):
    verify_guard_switch_trace(output, end_tick)
    path = ("HDKEE", "BOOJUMP", "SKALLEY2")
    position = 0
    with (output / "campaign.csv").open(newline="") as file:
        for row in csv.DictReader(file):
            if int(row["tick"]) > end_tick:
                break
            if position < len(path) and row["room"] == path[position]:
                position += 1
    if position != len(path):
        raise ValueError("missing the original reverse BOOJUMP crossing")


def verify(output):
    end = json.loads((output / "report.json").read_text())
    if (end["level"] != "t2" or end["room"] != "SKALLEY2" or end["replay"] != "0"
            or end["score"] != "8500" or end["lives"] != "3"
            or float(end["player_x"]) < 95.5):
        raise ValueError("did not return to the far side of the south spike gaps")
    verify_guard_return_trace(output, int(end["tick"]))
