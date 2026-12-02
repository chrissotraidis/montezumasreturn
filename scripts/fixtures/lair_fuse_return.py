"""Return to the original upper Lair fuse approach through the balance gate.

Use the same telemetry settings as lair_balance_gate.py.
"""

import json

from fixtures.lair_balance_gate import LairBalanceGate


class LairFuseReturn(LairBalanceGate):
    def play(self):
        yield from super().play()
        yield from self.cross_balance_door()
        yield from self.return_to_powered_plate()
        yield from self.descend_return_shaft()

    def cross_balance_door(self):
        yield from self.exact(-47.14, -15.8, 1.55)
        yield from self.exact(-46.85, -8.35, 2.7)
        yield from self.exact(-49.12, -8.35, 1.25)
        self.phase = "second launch to the open door"
        yield from self.wait_for(lambda: self.player_velocity("y") > 8, 4, "z")
        yield from self.wait_for(lambda: self.f("player_z") > .6, 4, "up")

        # The doorway's upper wall blocks a direct walk from the beam.
        # Descend instead onto the lowered door's ramp on the near side.
        yield from self.exact(-40.82, 2.15, 3.1)
        self.checkpoint("landed on the lowered door ramp", ("BASKTETT",))
        if not 10.2 < self.f("player_y") < 10.7:
            raise ValueError("missed the lowered door ramp")
        yield from self.enter_balance_gate()
        self.checkpoint("crossed the original balance gate", ("EXBASKT",))

    def enter_balance_gate(self):
        yield from self.exact(-40.82, 9.34, 3.15)

    def return_to_powered_plate(self):
        yield from self.exact(-45.1, 9.26, 1.75)
        yield from self.exact(-45.1, 13.45, 1.7)
        yield from self.exact(-44.31, 14.15, .85)
        yield from self.exact(-44.31, 16.73, 1.35)
        self.checkpoint("returned to the second shaft lift", ("STBASK2T",))
        self.phase = "riding the second shaft lift up"
        yield from self.wait_for(lambda: self.f("player_y") > 25.34, 12)
        yield from self.wait_for(lambda: self.f("player_x") < -46.29, 2, "down")
        yield from self.wait_for(lambda: self.f("player_x") < -49.3, 2, "down", "ctrl")
        yield from self.go(-53.10, 16.15, 2.5, .22)
        self.checkpoint("returned to the powered bouncer", ("ASTARTT",))
        if not self.active("BOUNCEB"):
            raise ValueError("the original powered bouncer did not stay enabled")
        yield from self.wait_for(lambda: self.f("player_x") < -61, 3, "down")
        yield from self.wait_for(lambda: self.f("player_y") > 24.65, 4, "down", "ctrl")
        yield from self.wait_for(lambda: self.f("player_x") > -52.95 and
                                 self.f("player_y") > 29.3, 5, "up")
        yield from self.hold(.3)
        yield from self.go(-50.79, 25.20, 5, .23)
        yield from self.go(-50.81, 34.96, 5, .26)
        self.checkpoint("returned to the drop shaft", ("STBHAL2T",))

    def descend_return_shaft(self):
        yield from self.exact(-50.07, 34.77, .85)
        self.checkpoint("collected the drop shaft melon", ("STBHAL2T",))
        yield from self.go(-43.66, 35.26, 3, .30)
        yield from self.hold(1)
        yield from self.exact(-43.44, 39.75, 2.25)
        self.checkpoint("reached the upper fuse approach", ("STBHAL2T", "BEGINT"))


def verify(output):
    row = json.loads((output / "report.json").read_text())
    if (row["room"] not in ("STBHAL2T", "BEGINT") or row["replay"] != "0" or
            row["level_mode"] != "0" or int(row["lives"]) != 3 or
            not -44 < float(row["player_x"]) < -42 or float(row["player_z"]) < 37.3 or
            not 4 < float(row["player_y"]) < 6):
        raise ValueError("did not cross the original balance gate and return to the upper fuse approach")


control = LairFuseReturn().control
