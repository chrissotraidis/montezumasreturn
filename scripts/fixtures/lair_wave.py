"""Cross the three floating rocks in the original WAVE room.

Use the lair_hop.py telemetry settings, with WAVE added to
MONTE_ENTITY_ANONYMOUS_ROOM.
"""

import json
import math

from fixtures.lair_boss import LairBoss
from fixtures.lair_hop import LairHop


class LairWave(LairHop):
    ROCKS = ((-37.5899, 147.9033), (-39.7939, 152.4803), (-38.7891, 156.4824))

    def play(self):
        yield from super().play()
        yield from self.wave_move(-37.8, 146.6, 1.18, jump=True)
        self.checkpoint("landed on WAVE rock 1", ("WAVE",))
        if self.f("player_y") < 37.9:
            raise ValueError("missed WAVE rock 1")

        yield from self.wave_move(-38.5, 149.13, 1.05)
        self.phase = "waiting for the second rock to rise above the wave"
        time, y = self.t, self.wave_rock(2)
        end = self.t + 7
        while self.t < end:
            yield ()
            next_time, next_y = self.t, self.wave_rock(2)
            if next_time > time:
                velocity = (next_y - y) / (next_time - time)
                # The original rock oscillates vertically at 2 radians/s.
                center = 36.88858
                forecast = center + (next_y - center) * math.cos(2.02) + velocity / 2 * math.sin(2.02)
                if forecast > 37.10:
                    break
            time, y = next_time, next_y
        else:
            raise ValueError("could not find an original WAVE rock interval")
        self.checkpoint("takeoff to WAVE rock 2")
        yield from self.wave_move(-39.75, 151.83, 1.06, jump=True)
        self.checkpoint("landed on WAVE rock 2", ("WAVE",))
        if self.f("player_y") < 37.5:
            raise ValueError("missed WAVE rock 2")

        yield from self.wave_move(-39.43, 153.14, .65)
        yield from self.wave_move(-39.00, 155.32, 1.03, jump=True)
        self.checkpoint("landed on WAVE rock 3", ("WAVE",))
        if self.f("player_y") < self.wave_rock(3) + .93:
            raise ValueError("missed WAVE rock 3")
        yield from self.wave_move(-38.21, 156.8, .9)
        self.phase = "riding the final WAVE rock toward its high point"
        yield from self.wait_for(lambda: self.wave_rock(3) > 37.56, 6)
        yield from self.wave_move(-37.75, 156.88, .28)
        yield from self.wave_move(-34.1, 157.21, 1.16, jump=True)
        yield from self.wave_move(-33.2, 157.21, 1.12)
        self.checkpoint("entered the original rope maze", ("ROPINTT",))

    def wave_rock(self, index):
        x, z = self.ROCKS[index - 1]
        hits = [float(row["y"]) for row in self.frame.entities.get("", ())
                if row["home_room"] == "WAVE" and row["x"] and
                abs(float(row["x"]) - x) < .02 and abs(float(row["z"]) - z) < .02]
        if len(hits) != 1:
            raise ValueError(f"missing original WAVE rock {index}: {hits}")
        return hits[0]

    def wave_move(self, x, z, seconds, jump=False):
        end = self.t + seconds
        while self.t < end:
            keys = LairBoss.steer(self, x, z)
            if jump:
                keys.append("ctrl")
            yield keys


def verify(output):
    row = json.loads((output / "report.json").read_text())
    if (row["room"] != "ROPINTT" or row["replay"] != "0" or row["level_mode"] != "0" or
            int(row["lives"]) != 3 or int(row["score"]) != 12200 or float(row["health"]) < .99 or
            float(row["player_y"]) < 38.7):
        raise ValueError("did not cross the original wave room and reach the maze ledge")


control = LairWave().control
