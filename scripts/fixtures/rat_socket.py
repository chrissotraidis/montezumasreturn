"""Take the Rat Race placement key to the original SPIRAL socket."""

import csv
import json

from fixtures.rat_back import RatBack


class RatSocket(RatBack):
    def play(self):
        yield from super().play()
        yield from self.install_key()

    def install_key(self):
        yield from self.point(61.49, -16.28, 2.12)
        yield from self.point(54.09, -16.28, 2.68)
        yield from self.point(54.20, -13.83, 1.15)
        self.checkpoint("at the foot of the original WELCOME spiral ramps")
        yield from self.jump((54.14, -13.81), (54.23, -13.81), (55.28, -13.82), .88)
        if self.f("player_y") < -1.53:
            raise ValueError("missed the foot of the first WELCOME ramp")
        spans = (
            ((55.22, -13.81), (56.19, -13.94), (58.37, -14.29), 1.08, .02),
            ((58.75, -14.57), (59.14, -15.03), (59.57, -17.29), .92, 1.80),
            ((59.54, -17.72), (59.40, -18.31), (58.99, -20.13), .92, 2.95),
            ((58.63, -20.53), (58.06, -20.78), (56.25, -21.38), .91, 4.15),
            ((55.89, -21.36), (55.33, -21.25), (53.68, -20.88), .90, 5.38),
            ((53.25, -20.67), (52.88, -20.15), (51.70, -18.22), 1.10, 6.36),
            # The outside edge of the last ramp clears the bouncing skull.
            ((51.69, -18.10), (51.75, -17.16), (52.03, -13.94), 1.04, 7.90),
        )
        for number, (run, takeoff, land, duration, height) in enumerate(spans, 1):
            yield from self.jump(run, takeoff, land, duration)
            if self.f("player_y") < height:
                raise ValueError(f"missed WELCOME spiral ramp {number}")
        yield from self.point(52.47, -10.08, 1.32)
        self.checkpoint("entered the upper south passage", ("SPIBOUND",))
        for x, z, t in ((52.90, -8.62, .80), (54.13, -7.76, .78), (56.75, -7.16, 1.10),
                        (57.98, -6.42, .73), (58.10, -4.35, .90)):
            yield from self.point(x, z, t)
        self.checkpoint("entered the original key socket room", ("SPIRAL",))
        yield from self.point(58.07, -1.15, 1.2)
        yield from self.point(51.64, -.34, 2.18)
        self.phase = "catching the original SPIRAL descent rope"
        end = self.t + 1.5
        while self.t < end and self.row["locomotion"] != "4":
            yield self.steer(51.59, .87)
        if self.row["locomotion"] != "4":
            raise ValueError("missed SPIRAL descent rope")
        yield from self.wait_for(lambda: self.f("player_y") < -.66, 6, "down")
        yield from self.hold(.095, "ctrl")
        # Release toward the wall, then step east after clearing the rope.
        yield from self.point(52.05, 2.44, 1.2)
        for x, z, seconds in ((56.37, 1.11, 1.65), (56.38, 4.34, 1.4),
                               (51.79, 4.44, 1.75), (51.80, 12.36, 2.63)):
            yield from self.point(x, z, seconds)
        self.checkpoint("circled the original SPIRAL columns")
        yield from self.jump((51.8, 11.97), (51.8, 12.40), (51.80, 14.57), .94)
        yield from self.point(50.30, 14.62, 1.15)
        self.phase = "waiting for the key to open the original SPIRAL door"
        yield from self.wait_for(lambda: any(row["active"] == "1" for row in self.frame.entities.get("ATE", ())), 4)
        self.checkpoint("placed ATEKEY into the original SPIRAL socket", ("SPIRAL",))
        yield from self.point(48.08, 14.65, 2.05)
        self.checkpoint("passed through the original placement key door", ("TOSPIND",))


def verify(output):
    end = json.loads((output / "report.json").read_text())
    if (end["level"] != "christ" or end["room"] != "TOSPIND" or end["replay"] != "0" or
            end["level_mode"] != "0" or int(end["lives"]) != 3 or int(end["score"]) != 10200):
        raise ValueError("did not pass the original placement key door into TOSPIND")
    with (output / "entities.csv").open(newline="") as source:
        moved = {row["id"] for row in csv.DictReader(source) if row["level"] == "christ" and (
            row["id"] == "ATE" and row["active"] == "1" or
            row["id"] == "SPDOOR" and row["y"] and float(row["y"]) < -3.8 or
            row["id"] == "DOORHI" and row["y"] and float(row["y"]) > -.8)}
    if moved != {"ATE", "SPDOOR", "DOORHI"}:
        raise ValueError("the original socket did not activate and move both door panels")


control = RatSocket().control
