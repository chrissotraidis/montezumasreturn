"""Take the original disc from the ZING shaft with keys only.

Use MONTE_ENTITY_ANONYMOUS_ROOM=ZING so verify can observe the disc's
removal. This direct start covers the first disc, not the whole level.
"""

import csv
import json

from fixtures.dragonfly_drain import DragonflyDrain


class DragonflyZing(DragonflyDrain):
    def play(self):
        yield from super().play()
        yield from self.enter_zing()
        yield from self.zing_disc()

    def enter_zing(self):
        yield from self.hold(.3)
        yield from self.steer_water(-11.2, -6.5, 2.6)
        yield from self.steer_water(-10.1, -10.45, 1.8, True)
        yield from self.steer_water(-8.7, -11.23, 1.15)
        yield from self.steer_water(-6.6, -11.23, 1.1, True)
        self.checkpoint("passed the ZING doorway", ("ZING",))

    def velocity(self, component):
        return float(self.frame.entities["PLAYER"][0][component])

    def zing_disc(self):
        self.phase = "touching the ZING launcher wall"
        yield from self.wait_for(lambda: self.velocity("vx") < -18, 9, "x")
        self.checkpoint("ZING wall launched Max west")
        yield from self.wait_for(lambda: self.velocity("vy") > 14.35, 1)
        # Let the fast rebound ride up the ramp before turning back.
        self.phase = "first right ZING bumper"
        yield from self.wait_for(lambda: self.f("player_x") > 4.82, 3, "x")
        self.checkpoint("bounced off first right ZING ledge")
        for keys in self.steer_water(-.78, -11.24, 4):
            if (self.f("player_x") < -.40 and self.f("player_y") > 8
                    and self.velocity("vy") > 15):
                break
            yield keys
        else:
            raise ValueError("missed the left ZING bumper")
        self.checkpoint("bounced off upper left ZING ledge")
        self.phase = "upper right ZING bumper"
        yield from self.wait_for(lambda: self.f("player_x") > 4.70, 3, "x")
        for keys in self.steer_water(4.92, -11.24, 3):
            if self.f("player_y") > 17.8 and self.velocity("vy") > 15:
                break
            yield keys
        else:
            raise ValueError("missed the upper right ZING bumper")
        self.checkpoint("bounced off upper right ZING ledge")
        # Clear the underside before moving toward the disc.
        self.phase = "rising above the disc platter"
        yield from self.wait_for(lambda: self.f("player_y") > 27.75, 1.8)
        yield from self.steer_water(2.04, -11.24, 2.25)
        if self.f("player_y") < 26.5:
            raise ValueError("did not land on the original disc platter")
        self.checkpoint("landed on the central disc platter")


control = DragonflyZing().control


def verify(output):
    end = json.loads((output / "report.json").read_text())
    tick = int(end["tick"])
    if end["room"] != "ZING" or end["lives"] != "3" or float(end["player_y"]) < 26.5:
        raise ValueError("did not finish on the original ZING disc platter")
    last_seen = {}
    with (output / "entities.csv").open(newline="") as file:
        for row in csv.DictReader(file):
            if row["id"] or row["room"] != "ZING" or row["home_room"] != "ZING":
                continue
            x, y, z = (float(row[key]) for key in ("x", "y", "z"))
            if abs(x - 2.04) < .04 and abs(z + 11.2455) < .04:
                if abs(y - 27.218) < .04:
                    last_seen["disc"] = int(row["tick"])
                if abs(y - 26.918) < .04:
                    last_seen["platter"] = int(row["tick"])
    if not (0 < tick - last_seen.get("disc", 0) < 100 and last_seen.get("platter", 0) >= tick):
        raise ValueError("the disc must disappear while the original platter remains")
