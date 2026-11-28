"""Use the original high hall bouncer and rope to reach WAVE.

Use the same telemetry settings as lair_stones.py.
"""

import json
import math

from fixtures.lair_boss import LairBoss
from fixtures.lair_stones import LairStones


class LairHop(LairStones):
    def south_release(self):
        return (self.f("player_z") > 138.7 and self.player_velocity("z") > 1.5 and
                self.f("player_y") > 39.9)

    def play(self):
        yield from super().play()
        yield from self.exact(-47.78, 133.49, 1.15)
        yield from self.exact(-40.55, 133.49, 2.45)
        self.checkpoint("approached the high hall bouncer")
        self.phase = "entering the original high hall bouncer"
        yield from self.wait_for(lambda: self.player_velocity("y") > 8, 2, "up")
        self.checkpoint("launched in the high hall", ("HOPHALLT",))

        self.phase = "rising to the crossbar height"
        end = self.t + 1.2
        while self.t < end and self.f("player_y") < 37.1:
            yield LairBoss.steer(self, -38.46, 133.48)
        yield from self.exact(-38.46, 135.60, 1.5)
        self.checkpoint("landed on the high hall crossbar", ("HOPHALLT",))
        if self.f("player_y") < 38.9:
            raise ValueError("missed the original high hall crossbar")

        yield from self.exact(-38.46, 135.78, .65)
        self.phase = "jumping from the crossbar to the original rope"
        yield from self.wait_for(lambda: self.f("player_z") > 136.02, 1, "x")
        yield from self.wait_for(lambda: self.row["locomotion"] == "5", 1.8, "x", "ctrl")
        self.checkpoint("caught the high hall horizontal rope")

        yield from self.aim(math.pi)
        self.phase = "swinging south toward the upper ledge"
        yield from self.wait_for(self.south_release, 4, "up")
        yield from self.hold(.11, "up", "ctrl")
        end = self.t + 2.9
        while self.t < end:
            yield LairBoss.steer(self, -38.46, 143.57)
        self.checkpoint("entered the wave room", ("WAVE",))


def verify(output):
    row = json.loads((output / "report.json").read_text())
    if (row["room"] != "WAVE" or row["replay"] != "0" or row["level_mode"] != "0" or
            int(row["lives"]) != 3 or int(row["score"]) != 12200 or float(row["health"]) < .99 or
            not 143.3 < float(row["player_z"]) < 143.95 or float(row["player_y"]) < 38.7):
        raise ValueError("did not land on the original WAVE entrance ledge")


control = LairHop().control
