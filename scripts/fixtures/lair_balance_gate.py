"""Open the original Lair balance gate with its movable weight.

Use the same anonymous rooms and entities as lair_basket.py, plus BASKDOOR.
"""

import csv
import json

from fixtures.lair_basket import LairBasket


class LairBalanceGate(LairBasket):
    def play(self):
        yield from super().play()
        yield from self.open_balance_gate()

    def weight(self):
        row = self.room_entity("BASKPUSH", "BASKTETT")
        return tuple(float(row[key]) for key in ("x", "y", "z"))

    def push_weight(self, axis, target, key, seconds, align=None):
        along = 0 if axis == "x" else 2
        across = 2 - along
        cross_axis = "z" if across == 2 else "x"
        positive, negative = ("x", "z") if across == 2 else ("up", "down")
        sign = 1 if key in ("up", "x") else -1
        deadline = self.t + seconds
        while sign * (self.weight()[along] - target) < 0:
            if self.t >= deadline:
                raise ValueError(f"could not move the weight to {axis} {target}: {self.weight()}")
            point = self.weight()[across]
            error = point - self.f("player_" + cross_axis)
            if align is not None:
                error += max(-.22, min(.22, (point - align) * .28))
            steering = max(-2.5, min(2.5, error * 8)) - self.player_velocity(cross_axis)
            keys = [key]
            if abs(steering) > .23:
                keys.append(positive if steering > 0 else negative)
            yield keys
        yield from self.hold(.65)

    def weight_on_lowered_beam(self):
        bx, by, _ = self.weight()
        return bx <= -45.8 and by >= 12.8

    def settle_fallen_weight(self):
        yield from self.hold(.7)

    def open_balance_gate(self):
        # The divider deflects the weight off the north side of the beam.
        self.phase = "rolling the weight from the beam to the floor"
        deadline = self.t + 5
        while self.weight()[1] > 9.3 and self.t < deadline:
            error = self.weight()[2] - self.f("player_z")
            steering = max(-1.8, min(1.8, error * 7)) - self.player_velocity("z")
            keys = ["down"]
            if abs(steering) > .35:
                keys.append("x" if steering > 0 else "z")
            yield keys
        yield from self.settle_fallen_weight()
        self.checkpoint("rolled the original weight onto the floor", ("BASKTETT",))
        bx, by, bz = self.weight()
        if by > 9.3:
            raise ValueError("the original weight did not fall to the floor")

        # Go around the east side of the launcher, then feed the weight
        # from its north end. The other side has a raised stone lip.
        yield from self.exact(bx - 1.65, bz - 2.15, 1.9)
        yield from self.exact(bx + 1.7, bz - 2.15, 1.4)
        yield from self.exact(bx + 1.65, bz, .95)
        yield from self.push_weight("x", -44.88, "down", 4)
        bx, _, bz = self.weight()
        yield from self.exact(bx + 1.65, bz + 1.8, 1)
        yield from self.exact(bx, bz + 1.8, .85)
        yield from self.push_weight("z", -14.35, "z", 9, -45.57)
        bx, _, bz = self.weight()
        yield from self.exact(bx + 1.7, bz + 1.7, 1.15)
        yield from self.exact(bx + 1.65, bz, .95)
        yield from self.push_weight("x", -48.37, "down", 5, -15.17)
        bx, _, _ = self.weight()
        yield from self.exact(bx + 1.55, -16.80, 1)
        yield from self.exact(bx, -16.80, .9)
        yield from self.push_weight("z", -12, "x", 6, -49.10)
        self.checkpoint("fed the weight into the original launcher", ("BASKTETT",))
        yield from self.hold(4.4)
        self.phase = "waiting for the balance door to lower"
        yield from self.wait_for(lambda: float(self.room_entity("BASKDOOR", "BASKTETT")["y"]) < 10.1, 8)
        self.checkpoint("opened the original balance gate", ("BASKTETT",))
        if not self.weight_on_lowered_beam():
            raise ValueError("the original weight is missing from the west balance beam")


def verify(output):
    row = json.loads((output / "report.json").read_text())
    if (row["room"] != "BASKTETT" or row["replay"] != "0" or row["level_mode"] != "0" or
            int(row["lives"]) != 3 or float(row["health"]) < .3):
        raise ValueError("did not open the original balance gate with all three lives")
    with (output / "entities.csv").open(newline="") as source:
        doors = [row for row in csv.DictReader(source) if row["id"] == "BASKDOOR" and
                 row["home_room"] == "BASKTETT"]
    if not doors or float(doors[0]["y"]) < 11.9 or float(doors[-1]["y"]) >= 10.1:
        raise ValueError("did not observe the original balance door lower")


control = LairBalanceGate().control
