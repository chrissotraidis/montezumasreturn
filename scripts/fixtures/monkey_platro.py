"""Cross Monkey Madness's original lava room by the moving float and beams.

Use MONTE_ENTITY_ANONYMOUS_ROOM=PLATRO and --entity-ids=PLAYER.
"""

from fixtures.monkey_opening import MonkeyOpening


class MonkeyPlatro(MonkeyOpening):
    def float_x(self):
        for row in self.frame.entities.get("", ()):
            if (row["home_room"] == "PLATRO" and abs(float(row["y"]) + 4.74548) < .04
                    and abs(float(row["z"]) - 26.5541) < .04):
                return float(row["x"])
        raise ValueError("missing original right lava float")

    def wait_for_eastbound_float(self, beam):
        prior = self.float_x()
        end = self.t + 21
        while self.t < end:
            position = self.float_x()
            if beam - .16 < position < beam + .38 and position > prior:
                return
            prior = position
            yield ()
        raise ValueError("float did not pass the beam on its eastbound leg")

    def cross_lava(self, shore_x):
        yield from self.steer_water(-10.4, 25.54, 2.05)
        self.checkpoint("PLATRO boarding ramp", ("PLATRO",))
        self.phase = "waiting for the right float"
        yield from self.wait_for(lambda: self.float_x() < -7.41, 19)
        yield from self.steer_water(-7.35, 26.32, 1.08, True)
        if self.f("player_y") < -4.3:
            raise ValueError("missed right float")
        self.checkpoint("boarded right float")

        # The beams cross above the float and stop Max if he stays aboard.
        # Hop onto each beam, then step down onto the next eastbound float.
        for i, beam in enumerate((-6.122, -1.875, 2.251, 6.235), 1):
            self.phase = f"riding toward beam {i}"
            yield from self.wait_for(lambda: self.f("player_x") > beam - .78, 6)
            yield from self.steer_water(beam, 26.25, .86, True)
            yield from self.hold(.18)
            if self.f("player_y") < -3.55 or abs(self.f("player_x") - beam) > .43:
                raise ValueError(f"missed beam {i}")
            self.checkpoint(f"landed on Platro beam {i}")
            yield from self.wait_for_eastbound_float(beam)
            end = self.t + .89
            while self.t < end:
                yield from self.steer_water(self.float_x() + (.55 if i == 4 else .20),
                                            26.30, .064)
            if self.f("player_y") < -4.4 or abs(self.f("player_x") - self.float_x()) > 1.12:
                raise ValueError("missed reboarding right float")
            self.checkpoint("back on the right float")
        end = self.t + 2.5
        while self.f("player_x") < 8.73 and self.t < end:
            yield from self.steer_water(self.float_x() + .72, 26.18, .08)
        yield from self.steer_water(shore_x, 25.56, 1.14, True)
        if self.f("treasure") < 7:
            raise ValueError("expected the original pearls from all four beams")

    def play(self):
        yield from super().play()
        yield from self.cross_lava(12.10)
        self.checkpoint("entered HUBEAST", ("HUBEAST",))


control = MonkeyPlatro().control
