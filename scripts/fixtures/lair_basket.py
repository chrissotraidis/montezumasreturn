"""Reach the far side of the original Lair balance weight.

Use the same anonymous rooms and entities as lair_francis.py, plus BASKPUSH.
"""

import csv
import json

from fixtures.lair_francis import LairFrancis


class LairBasket(LairFrancis):
    def play(self):
        yield from super().play()
        yield from self.reach_balance_weight()

    def reach_balance_weight(self):
        yield from self.exact(-23.36, -16, 1.35)
        yield from self.exact(-32.5, -16, 3.25)
        self.checkpoint("entered BASKTETT through its small door", ("BASKTETT",))
        yield from self.exact(-47.14, -15.8, 5.4)
        yield from self.exact(-46.85, -8.35, 2.7)
        yield from self.exact(-49.12, -8.35, 1.25)
        self.phase = "entering the inclined bouncer"
        yield from self.wait_for(lambda: self.player_velocity("y") > 8, 4, "z")

        self.phase = "preserving the launch toward the beam"
        yield from self.wait_for(lambda: self.f("player_z") > .7, 4, "x")
        yield from self.exact(-49.1, 4.39, 2)
        self.checkpoint("landed at the west end of the balance beam", ("BASKTETT",))
        if self.f("player_y") < 14:
            raise ValueError("missed the original balance beam")

        # Jump near the divider's north point, where it is narrowest.
        yield from self.exact(-42.64, 4.39, 2.35)
        yield from self.exact(-42.64, 3.105, .85)
        self.phase = "jumping the narrow end of the divider"
        yield from self.wait_for(lambda: self.f("player_x") > -41.67, 2, "up")
        yield from self.hold(.93, "up", "ctrl")
        yield from self.exact(-35.86, 3.105, 2.1)
        yield from self.exact(-35.85, 4.4, .9)
        self.checkpoint("reached the east side of the original balance weight", ("BASKTETT",))
        weight = self.room_entity("BASKPUSH", "BASKTETT")
        if (self.f("player_y") < 14 or self.f("player_x") < float(weight["x"]) + 1.2 or
                not -37.4 < float(weight["x"]) < -37.2 or float(weight["y"]) < 14):
            raise ValueError("missed the original balance beam landing behind the weight")


def verify(output):
    row = json.loads((output / "report.json").read_text())
    if (row["room"] != "BASKTETT" or row["replay"] != "0" or row["level_mode"] != "0" or
            int(row["lives"]) != 3 or float(row["health"]) < .3 or
            float(row["player_x"]) < -36.10 or float(row["player_y"]) < 14):
        raise ValueError("did not reach the original east balance beam with all three lives")
    with (output / "entities.csv").open(newline="") as source:
        if not any(row["id"] == "BASKPUSH" and row["home_room"] == "BASKTETT" and
                   row["active"] == "1" and row["x"] and -37.4 < float(row["x"]) < -37.2
                   for row in csv.DictReader(source)):
            raise ValueError("did not observe the original balance weight")


control = LairBasket().control
