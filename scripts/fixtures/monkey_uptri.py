"""Climb the original five moving UPTRI lifts with the double-arrow."""

from fixtures.monkey_glasses_west import MonkeyGlassesWest


class MonkeyUptri(MonkeyGlassesWest):
    def lift(self, x, z):
        return min(float(r["y"]) for r in self.frame.entities.get("", ())
                    if r["home_room"] == "UPTRI" and float(r["y"]) < -2 and abs(float(r["x"]) - x) < .05
                    and abs(float(r["z"]) - z) < .05)

    def play(self):
        yield from super().play()
        yield from self.hold(3.06)
        yield from self.steer_water(-11.1, 3.87, 1.8)
        yield from self.steer_water(-15.36, 3.18, 1.56)
        yield from self.steer_water(-18.13, 1.91, 1.20)
        self.checkpoint("climbed the LOWUPTRI ramp", ("LOWUPTRI",))
        self.checkpoint("aligned to jump onto the lowest UPTRI lift")
        yield from self.steer_water(-20.45, .27, 1.08, True)
        yield from self.hold(.27)
        self.checkpoint("reached the UPTRI floor", ("UPTRI",))
        yield from self.steer_water(-19.62, 3.72, 1.42)
        self.checkpoint("waiting clear of the lowest lift")
        self.phase = "waiting for the lowest lift to descend"
        yield from self.wait_for(lambda: self.lift(-20.803,-.008) < -9.78, 8)
        self.checkpoint("lowest lift close to the floor")
        yield from self.steer_water(-20.23, 1.10, 1.08, True)
        self.checkpoint("jumped onto the lowest lift")
        self.phase = "riding the lowest original UPTRI lift"
        yield from self.wait_for(lambda: self.f("player_y") > -1.7, 7)
        self.checkpoint("rode lowest UPTRI lift")
        yield from self.steer_water(-19.64, 1.91, .36)
        self.checkpoint("at the transfer edge of the lowest lift")
        yield from self.steer_water(-17.46, 6.13, 1.29, True)
        yield from self.hold(.24)
        self.checkpoint("landed on the second UPTRI lift")
        yield from self.steer_water(-15.88, 5.31, .70)
        self.phase = "riding the second UPTRI lift"
        yield from self.wait_for(lambda: self.f("player_y") > 3.08, 7)
        self.checkpoint("rode the second UPTRI lift")
        self.checkpoint("at the transfer edge of the second lift")
        yield from self.steer_water(-13.29, 1.26, 1.35, True)
        yield from self.hold(.23)
        self.checkpoint("landed on the third UPTRI lift")
        self.phase = "riding the third UPTRI lift"
        yield from self.wait_for(lambda: self.f("player_y") > 9.5, 7)
        self.checkpoint("rode the third UPTRI lift")
        yield from self.steer_water(-14.57,-.14, .46)
        self.checkpoint("at the transfer edge of the third lift")
        yield from self.steer_water(-19.26, .1, 1.53, True)
        yield from self.hold(.23)
        self.checkpoint("landed on the fourth UPTRI lift")
        self.phase = "riding the fourth UPTRI lift"
        yield from self.wait_for(lambda: self.f("player_y") > 17.7, 7)
        self.checkpoint("rode the fourth UPTRI lift")
        yield from self.steer_water(-19.47, 1.93, .63)
        self.checkpoint("at the transfer edge of the fourth lift")
        yield from self.steer_water(-17.42, 5.94, 1.39, True)
        yield from self.hold(.24)
        self.checkpoint("landed on the top UPTRI lift")
        if self.f("player_y") < 12.5:
            raise ValueError("missed the top original lift")
        yield from self.leave_tower()

    def leave_tower(self):
        yield from self.steer_water(-16.69, 9.36, 1.25)
        self.checkpoint("near the top lift exit edge")
        self.phase = "riding the top UPTRI lift"
        yield from self.wait_for(lambda: self.f("player_y") > 22.05, 8)
        yield from self.steer_water(-16.68, 12.7, 1.13, True)
        self.checkpoint("entered OBHALL", ("OBHALL",))


control = MonkeyUptri().control
