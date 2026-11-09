"""Cross the original TBOUNCET lava gap and upper CONNIE conveyors.

Add CONNIE to the anonymous room list used by lair_maze.py.
"""

import json
import math

from fixtures.lair_boss import LairBoss
from fixtures.lair_maze import LairMaze


class LairUpper(LairMaze):
    steer = LairBoss.steer
    settle = LairBoss.settle

    def play(self):
        yield from super().play()
        yield from self.long_bounce()
        yield from self.cross_conveyors()

    def long_bounce(self):
        yield from self.settle(-22.98, 142.4, 1.35)
        yield from self.aim(0)
        # Brake onto the higher half of the original plate. Entering at full
        # speed launches from lower on the ramp and catches its stone lip.
        self.phase = "walking onto the inclined TBOUNCET launch plate"
        end = self.t + 3.5
        while self.t < end and not (self.player_velocity("y") > 8 and self.player_velocity("z") < -6):
            yield self.steer(-22.98, 139.60)
        if self.player_velocity("y") < 8:
            raise ValueError("missed the original inclined bumper")
        self.checkpoint("launched across the original upper lava pool", ("TBOUNCET",))

        self.phase = "crossing the long upper lava pool"
        end = self.t + 6
        while self.t < end and not (self.f("player_z") < 116.5 and 41.55 < self.f("player_y") < 44):
            keys = ["up"]
            dx = -22.98 - self.f("player_x")
            if abs(dx) > .25:
                keys.append("x" if dx > 0 else "z")
            if self.row["locomotion"] == "6":
                keys.append("ctrl")
            if self.f("player_z") < 113.8:
                keys = ["down"]
            yield keys
        self.checkpoint("reached the north side of the lava pool", ("TBOUNCET",))
        if self.f("player_z") >= 116.5 or self.f("player_y") < 41.55:
            raise ValueError("missed the original upper lava shelf")
        yield from self.settle(-22.98, 114.55, .95)
        yield from self.settle(-23.12, 111.46, 1.7)
        yield from self.settle(-32.37, 111.46, 3.05)
        self.checkpoint("entered the upper CONNIE ledge", ("CONNIE",))

    def plates(self):
        for entity in self.frame.entities.get("", ()):
            if entity["home_room"] != "CONNIE" or entity["active"] != "1" or not entity["x"]:
                continue
            x, y, z = (float(entity[k]) for k in ("x", "y", "z"))
            # Pearls share the Z coordinate, but their highest point is y36.65.
            if abs(z - 111.5552) < .016 and 37.30 < y < 37.8:
                yield x, y

    def cross_conveyors(self):
        yield from self.settle(-38.2, 111.54, 2)
        yield from self.aim(-math.pi / 2)
        self.checkpoint("at the lip above the original conveyors", ("CONNIE",))
        self.phase = "finding the original conveyor moving toward the ledge"
        end = self.t + 12
        while self.t < end:
            if any(-45.8 < x < -43.7 for x, _ in self.plates()):
                break
            yield self.steer(-38.22, 111.54)
        else:
            raise ValueError("could not locate an original moving conveyor platform")
        yield from self.settle(-41.67, 111.54, 1.65)
        self.checkpoint("landed on the upper conveyor", ("CONNIE",))
        if self.f("player_y") < 37.8:
            raise ValueError("missed the original upper conveyor")

        for _ in range(3):
            self.phase = "moving west to the current platform edge"
            end = self.t + 4.5
            while self.t < end:
                x = self.f("player_x")
                platforms = [px for px, y in self.plates() if y > 37.35 and abs(px - x) < 3.95]
                if platforms and x < min(platforms) - 3.12:
                    break
                yield self.steer(-59.7, 111.51)
            else:
                raise ValueError("did not reach the conveyor's jump edge")
            self.checkpoint("at the west edge of a conveyor", ("CONNIE",))
            yield from self.wave_move(-59.7, 111.51, .98, jump=True)
            yield from self.wave_move(-59.7, 111.51, .15)
            self.checkpoint("crossed to the next upper conveyor", ("CONNIE",))
            if self.f("player_y") < 37.7:
                raise ValueError("fell off the original conveyors")


def verify(output):
    row = json.loads((output / "report.json").read_text())
    if (row["room"] != "CONNIE" or row["replay"] != "0" or row["level_mode"] != "0" or
            int(row["lives"]) != 3 or int(row["score"]) != 13200 or float(row["health"]) < .99 or
            float(row["player_y"]) < 38 or not -58 < float(row["player_x"]) < -57):
        raise ValueError("did not cross the original lava gap and reach the fourth conveyor")


control = LairUpper().control
