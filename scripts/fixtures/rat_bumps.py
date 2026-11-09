"""Cross the original Rat Race MRBUMP moving platforms with the flower key."""

import csv
import json
import math

from fixtures.rat_shooter import RatShooter


class RatBumps(RatShooter):
    def play(self):
        yield from super().play()
        yield from self.cross_bumpers()

    def bump(self, number):
        row = next((r for r in self.frame.entities.get(f"BUMP{number}", ()) if r["x"]), None)
        if row is None:
            raise ValueError(f"missing original BUMP{number} object")
        return tuple(float(row[k]) for k in ("x", "y", "z"))

    def jump_to_bump(self, number, offset, run):
        center = {0: 3.173583, 2: 4.173583, 5: 5.173583, 8: 6.173583}[number]
        self.phase = f"waiting for original BUMP{number} landing height"
        end = self.t + 8
        prev_t, prev_y = self.t, self.bump(number)[1]
        while self.t < end:
            _, y, _ = self.bump(number)
            t = self.t
            dt = t - prev_t
            rate = (y - prev_y) / dt if dt > 0 else 0
            future = center + (y - center) * math.cos(.45) + 2 * rate * math.sin(.45)
            if dt > 0 and (-.70 < future + .63 - self.f("player_y") < .73 or self.player_v("y") > 3.4):
                break
            prev_t, prev_y = t, y
            yield self.steer(*run)
        else:
            raise ValueError(f"no safe landing phase for original BUMP{number}")
        self.phase = f"jumping onto original BUMP{number}"
        start = self.t
        # When a plate flips, its upward impulse lasts much longer than a
        # standing jump. Follow the next deck through the whole flight.
        while self.t < start + 2.60:
            x, _, z = self.bump(number)
            keys = self.steer(x + offset[0], z + offset[1])
            if self.t < start + .65:
                keys.append("ctrl")
            yield keys
            x, y, z = self.bump(number)
            if (self.t > start + .48 and abs(self.f("player_y") - y - .63) < .25 and
                    abs(self.f("player_x") - x) < .78 and abs(self.f("player_z") - z) < .78 and
                    abs(self.player_v("y")) < 2.4):
                self.checkpoint(f"landed on original BUMP{number}")
                return
        raise ValueError(f"missed original BUMP{number}")

    def cross_bumpers(self):
        yield from self.jump_to_bump(0, (-.21, 0), (-10.33, -5.64))
        yield from self.point(-7.27, -5.64, .35)
        yield from self.jump_to_bump(2, (-.12, .13), (-7.25, -5.62))
        yield from self.point(-4.25, -5.35, .36)
        yield from self.jump_to_bump(5, (-.11, -.17), (-4.22, -5.33))
        yield from self.point(-1.26, -3.28, .36)
        yield from self.jump_to_bump(8, (-.11, -.17), (-1.22, -3.25))
        self.phase = "jumping onto the original MRBUMP east shelf"
        end = self.t + 5.5
        while self.t < end and self.f("player_y") < 6.75:
            yield self.steer(1.80, -1.62)
        end = self.t + 1.30
        while self.t < end:
            yield ["ctrl", *self.steer(4.95, -1.78)]
        yield from self.point(5.52, -3.05, .90)
        self.checkpoint("landed on original MRBUMP east shelf", ("MRBUMP",))
        if self.f("player_y") < 7:
            raise ValueError("missed original MRBUMP east shelf")
        yield from self.point(8.11, -3.04, 1.10)
        self.checkpoint("exited original MRBUMP into MRTOP", ("MRTOP",))


def verify(output):
    end = json.loads((output / "report.json").read_text())
    if (end["level"] != "christ" or end["room"] != "MRTOP" or end["replay"] != "0" or
            end["level_mode"] != "0" or int(end["lives"]) != 3 or int(end["score"]) != 14100 or
            float(end["player_y"]) < 7.6):
        raise ValueError("did not cross the original MRBUMP room with the flower key")
    with (output / "campaign.csv").open(newline="") as source:
        players = {row["tick"]: row for row in csv.DictReader(source) if row["room"] == "MRBUMP"}
    expected = {"BUMP0", "BUMP2", "BUMP5", "BUMP8"}
    landed = set()
    with (output / "entities.csv").open(newline="") as source:
        for row in csv.DictReader(source):
            player = players.get(row["tick"])
            if player and row["id"] in expected and row["active"] == "1" and row["x"]:
                dx, dy, dz = (float(player[f"player_{axis}"]) - float(row[axis]) for axis in "xyz")
                if abs(dx) < .78 and abs(dz) < .78 and abs(dy - .63) < .25:
                    landed.add(row["id"])
    if landed != expected:
        raise ValueError(f"missing the original MRBUMP landings: {sorted(expected - landed)}")


control = RatBumps().control
