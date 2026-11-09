"""Cross the original Aztec Circus roller and reach the far hall.

Use aztec_circus_lift.py's settings and add ROLLERM to the anonymous room list.
"""

from fixtures.aztec_circus_lift import AztecCircusLift


class AztecCircusRoller(AztecCircusLift):
    def roller_z(self):
        for row in self.frame.entities.get("", ()):
            if (row["home_room"] == "ROLLERM" and row["active"] == "1" and row["x"] and
                    abs(float(row["x"]) - 50.14132) < .05 and
                    2.7 < float(row["y"]) < 6.7 and 130 < float(row["z"]) < 150):
                return float(row["z"])
        raise ValueError("missing the live roller; include ROLLERM in MONTE_ENTITY_ANONYMOUS_ROOM")

    def ride_roller(self):
        self.phase = "approaching the original roller"
        yield from self.drive(50.11, 152.08, .88)
        yield from self.drive(50.14, 151.28, .72)
        deadline = self.t + 35
        while self.t < deadline:
            if self.roller_z() >= 148.78:
                break
            yield self.steering(50.14, 151.27, maximum=1.1)
        else:
            raise ValueError("roller did not approach the near shelf")
        yield from self.drive(50.14, 149.00, .30, jump=True)
        yield from self.drive(50.14, 149.05, .65, maximum=3.15)
        self.checkpoint("landed on the original roller", ("ROLLERM",))

        previous_z = self.roller_z()
        deadline = self.t + 24
        while self.t < deadline:
            z = self.roller_z()
            vz = (z - previous_z) / self.f("sim_dt")
            previous_z = z
            if z < 131.66 and self.f("player_y") > 7.15:
                break
            if self.f("player_y") < 4.9:
                raise ValueError("fell below the original roller surface")
            yield self.steering(50.14, z, maximum=3.25, feed=(0, vz))
        else:
            raise ValueError("missed the far roller endpoint")
        yield from self.drive(50.14, 128.05, .34, jump=True)
        yield from self.drive(50.14, 128.04, .85)
        if self.f("player_y") < 8.75:
            raise ValueError("missed the far roller shelf")
        self.checkpoint("jumped off at the far roller shelf")
        yield from self.drive(55.31, 128.16, 1.8)
        self.checkpoint("crossed the original roller room", ("BLADHALL",))

    def play(self):
        yield from super().play()
        yield from self.ride_roller()


control = AztecCircusRoller().control
