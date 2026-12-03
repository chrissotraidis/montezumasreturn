"""Use the original three-rope route through ROPINTT to TBOUNCET.

Use the same telemetry settings as lair_wave.py.
"""

import csv
import json
import math

from fixtures.lair_wave import LairWave


class LairMaze(LairWave):
    def north_transfer(self):
        return (self.f("player_z") < 152.25 and self.player_velocity("z") < -1.6 and
                self.player_velocity("y") > 1)

    def vertical_approach_key(self):
        return "up"

    def reach_vertical_maze_rope(self):
        self.phase = "crossing the lower rope toward the vertical rope"
        yield from self.wait_for(lambda: self.f("player_x") > -29.24, 4, "x")
        yield from self.hold(.15)
        self.checkpoint("at the first rope transfer")
        self.phase = "swinging north toward the vertical rope"
        yield from self.wait_for(self.north_transfer, 6, "up")
        yield from self.hold(.095, "up", "ctrl")
        self.phase = "catching the vertical rope"
        end = self.t + 1.7
        while self.t < end and self.row["locomotion"] != "4":
            keys = [self.vertical_approach_key()]
            if self.f("player_x") > -28.93:
                keys.append("z")
            if self.f("player_x") < -29.19:
                keys.append("x")
            yield keys
        self.checkpoint("transferred to the vertical rope")
        if self.row["locomotion"] != "4":
            raise ValueError("did not catch the original ROPINTT vertical rope")

    def play(self):
        yield from super().play()
        yield from self.wave_move(-33.22, 153.75, 1.65)
        yield from self.aim(0)
        self.checkpoint("north edge of the rope maze entry")
        yield from self.hold(.24, "ctrl")
        self.phase = "catching the west end of the first horizontal rope"
        yield from self.wait_for(lambda: self.row["locomotion"] == "5", 1.5, "up", "ctrl")
        self.checkpoint("caught the first rope in ROPINTT")

        yield from self.reach_vertical_maze_rope()
        yield from self.wait_for(lambda: self.f("player_y") > 44.45, 8, "up")
        self.checkpoint("climbed the maze's vertical rope")

        # On vertical ropes, turn inputs orbit the rope in the opposite direction.
        for _ in range(12):
            error = math.remainder(-self.f("yaw"), math.tau)
            if abs(error) < .025:
                break
            yield from self.seq((min(.30, max(.034, (abs(error) - .04) / 3.05)),
                                 "left" if error > 0 else "right"), (.16,))
        yield from self.hold(.095, "ctrl")
        self.phase = "transferring to the upper horizontal rope"
        yield from self.wait_for(lambda: self.row["locomotion"] == "5", 1.4, "up")
        self.checkpoint("caught the upper horizontal rope")

        yield from self.wait_for(lambda: self.f("player_x") > -23.28, 5, "x")
        yield from self.hold(.13)
        self.phase = "swinging north toward the high exit"
        yield from self.wait_for(lambda: self.f("player_z") < 148.32 and
                                self.player_velocity("z") < -1.4 and self.player_velocity("y") > 1,
                                6, "up")
        yield from self.hold(.095, "up", "ctrl")
        yield from self.wave_move(-23.14, 144.6, 2.4)
        self.checkpoint("exited the original rope maze", ("TBOUNCET",))


def verify(output):
    row = json.loads((output / "report.json").read_text())
    if (row["room"] != "TBOUNCET" or row["replay"] != "0" or row["level_mode"] != "0" or
            int(row["lives"]) != 3 or int(row["score"]) != 12200 or float(row["health"]) < .99 or
            float(row["player_y"]) < 41.7):
        raise ValueError("did not exit the original rope maze with all three lives")
    with (output / "campaign.csv").open(newline="") as source:
        transfers = iter((("5", 39.5), ("4", 44.45), ("5", 43.5)))
        mode, height = next(transfers)
        for frame in csv.DictReader(source):
            if frame["room"] == "ROPINTT" and frame["locomotion"] == mode and float(frame["player_y"]) > height:
                point = next(transfers, None)
                if point is None:
                    return
                mode, height = point
    raise ValueError("did not observe the original horizontal, vertical, and upper rope transfers")


control = LairMaze().control
