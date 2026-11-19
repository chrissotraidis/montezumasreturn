"""Traverse the original skull maze to the west keyholes in MAZER."""

import csv
import json

from fixtures.spikes_return import SpikesReturn, verify_return_trace


class SpikesMaze(SpikesReturn):
    def play(self):
        yield from super().play()
        yield from self.open_maze()
        yield from self.reach_mazer()

    def open_maze(self):
        yield from self.aim(0)
        self.phase = "let the actual skull door rise before entering"
        yield from self.wait_for(lambda: self.height("SKIN") > 16.70, 6)
        self.checkpoint("original skull door is raised")

    def maze_skull(self, moving):
        return next(e for e in self.frame.entities.get("", ()) if
                    e["home_room"] == "MZENTER" and e["x"] and e["y"]
                    and abs(float(e["x"]) - 59.74699) < .016
                    and (float(e["z"]) < -20.7 if moving else abs(float(e["z"]) + 18.01365) < .025)
                    and 13.7 < float(e["y"]) < 15.8)

    def reach_mazer(self):
        self.phase = "pass below the first bouncing skull"
        last = float(self.maze_skull(False)["y"])
        deadline = self.t + 4
        while self.t < deadline:
            height = float(self.maze_skull(False)["y"])
            if 14.16 < height < 14.47 and height > last:
                break
            last = height
            yield ()
        else:
            raise ValueError("maze entrance skull did not bounce")
        yield from self.wait_for(lambda: self.f("player_z") < -19.53, 4, "up")
        self.checkpoint("passed first maze skull")
        self.phase = "jump over the second maze skull"
        yield from self.wait_for(lambda: self.f("player_z") < float(self.maze_skull(True)["z"]) + 1.76, 3, "up")
        self.checkpoint("start jump over second maze skull")
        yield from self.hold(.88, "ctrl", "up")
        yield from self.wait_for(lambda: self.f("player_z") < -25.96, 5, "up")
        self.checkpoint("passed second maze skull")
        yield from self.steer((59.73, -26.83), .68)
        yield from self.steer((63.26, -26.90), 1.36)
        self.checkpoint("entered MZRIGHT", ("MZRIGHT",))
        turns = ((63.56, -28.06, .70), (64.32, -29.04, .67),
                 (66.12, -29.30, .78), (67.67, -29.76, .75),
                 (67.69, -31.87, .96))
        for index, (x, z, seconds) in enumerate(turns):
            yield from self.maze_turn(index, (x, z), seconds)
        self.checkpoint("entered MZT", ("MZT",))
        yield from self.steer((67.69, -32.69), .58)
        yield from self.steer((66.40, -33.14), .74)
        self.checkpoint("lined up the stationary MZT skull")
        yield from self.hold(.10, "ctrl")
        yield from self.steer((63.72, -33.15), 1.08, jump=True)
        self.checkpoint("jumped across the original MZT skull")
        if self.f("player_x") > 64.18:
            raise ValueError("could not clear the MZT skull")
        yield from self.steer((62.33, -33.35), .76)
        yield from self.steer((62.27, -35.56), 1.03)
        self.checkpoint("entered MZEXIT", ("MZEXIT",))
        for x, z, seconds in ((62.44, -36.51, .66), (61.0, -36.98, .74),
                              (58.70, -37.44, .96), (57.23, -38.01, .80),
                              (57.19, -39.24, .78)):
            yield from self.steer((x, z), seconds)
        self.checkpoint("entered the original ring room", ("MAZER",))
        yield from self.steer((53.38, -39.24), 1.37)
        yield from self.steer((51.98, -39.24), .95, jump=True)
        self.checkpoint("reached MAZER west shelf")
        if self.f("player_y") < 14.48:
            raise ValueError("missed the original MAZER west shelf")
        yield from self.steer((51.98, -46.84), 2.52)
        yield from self.hold(.10, "ctrl")
        yield from self.steer((51.99, -48.27), .98, jump=True)
        self.checkpoint("climbed to the north MAZER ramp")

    def maze_turn(self, index, target, seconds):
        yield from self.steer(target, seconds)


control = SpikesMaze().control


def verify_maze_trace(output, end_tick):
    verify_return_trace(output, end_tick)
    path = ("MZENTER", "MZRIGHT", "MZT", "MZEXIT", "MAZER")
    position = 0
    with (output / "campaign.csv").open(newline="") as file:
        for row in csv.DictReader(file):
            if int(row["tick"]) > end_tick:
                break
            if position < len(path) and row["room"] == path[position]:
                position += 1
    if position != len(path):
        raise ValueError("missing the original sequence of maze rooms")


def verify(output):
    end = json.loads((output / "report.json").read_text())
    if (end["level"] != "t2" or end["room"] != "MAZER" or end["replay"] != "0"
            or end["score"] != "2500" or end["lives"] != "3"
            or float(end["player_y"]) < 15 or float(end["player_z"]) > -48):
        raise ValueError("did not reach the original west keyholes")
    verify_maze_trace(output, int(end["tick"]))
