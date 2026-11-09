"""Collect the original double-arrow from the low floor of GLASSES.

Use MONTE_ENTITY_ANONYMOUS_ROOM=PLATRO,HUB and --entity-ids=PLAYER.
"""

from fixtures.monkey_opening import MonkeyOpening
from fixtures.monkey_platro import MonkeyPlatro


class MonkeyGlasses(MonkeyPlatro):
    def west_lift_y(self):
        return next(float(row["y"]) for row in self.frame.entities.get("", ())
                    if row["home_room"] == "HUB" and abs(float(row["x"]) - 18.18) < .03)

    def enter_glasses(self):
        yield from MonkeyOpening.play(self)
        yield from self.cross_lava(11.29)
        self.checkpoint("on the PLATRO far shore", ("PLATRO",))
        yield from self.hold(2.13)
        yield from self.steer_water(12.04, 25.55, .52)
        self.checkpoint("entered HUBEAST", ("HUBEAST",))
        yield from self.steer_water(16.11, 25.70, 1.57)
        self.checkpoint("HUBEAST east side approach")
        yield from self.steer_water(16.23, 28.46, 1.05, True)
        yield from self.steer_water(16.27, 30.17, .84)
        self.checkpoint("passed HCHUCK along the east wall")
        yield from self.steer_water(17.83, 30.20, .99, True)
        self.checkpoint("entered HUB", ("HUB",))
        yield from self.steer_water(16.33, 30.18, .66)
        self.checkpoint("at the first HUB lift takeoff")
        self.phase = "waiting for the first HUB lift to lower"
        yield from self.wait_for(lambda: self.west_lift_y() < -3.70, 6)
        yield from self.steer_water(18.31, 30.18, 1.04, True)
        self.checkpoint("first HUB lift boarding")
        self.phase = "riding up the first HUB lift"
        yield from self.wait_for(lambda: self.f("player_y") > -.85 and self.f("player_x") > 17, 8)
        self.checkpoint("top of the first HUB lift")
        yield from self.steer_water(22.20, 30.19, 1.6, True)
        self.checkpoint("crossed the first HUB ramp")
        yield from self.steer_water(25.8, 30.21, 1.40)
        yield from self.steer_water(25.8, 31.04, .60)
        self.phase = "waiting to drop below the HUB ramp"
        yield from self.wait_for(lambda: self.f("player_y") < -5.50, 6)
        self.checkpoint("at lower HUB floor")
        yield from self.steer_water(21.48, 30.32, 1.64)
        yield from self.steer_water(19.73, 30.18, 1.12)
        self.phase = "dropping into HUBBOT"
        yield from self.wait_for(lambda: self.room == "HUBBOT", 5)
        yield from self.hold(1.4)
        self.checkpoint("landed in HUBBOT", ("HUBBOT",))
        yield from self.steer_water(19.66, 25.52, 3.05)
        self.checkpoint("entered GLASSES", ("GLASSES",))

    def collect_arrow(self):
        initial_score = int(self.row["score"])
        initial_lives = int(self.row["lives"])
        for x, z, duration in (
            (17.96, 23.27, 1.05), (16.25, 21.44, .90), (12.05, 17.11, 1.85),
            (4.7, 10.39, 3), (-.04, 5.97, 1.98),
        ):
            yield from self.steer_water(x, z, duration)
        if int(self.row["score"]) != initial_score + 100 or int(self.row["lives"]) != initial_lives:
            raise ValueError("double-arrow pickup did not award its original 100 points")
        self.checkpoint("collected the original double-arrow", ("GLASSES",))

    def climb_glasses_ramp(self, steps=9):
        for x, z, duration in ((4.7, 10.39, 2), (10.96, 16.65, 2.80), (11.76, 17.86, .72)):
            yield from self.steer_water(x, z, duration)
        self.checkpoint("below the low end of the GLASSES ramp")
        ramp = (
            (12.48, 18.48, -20.9), (13.44, 19.44, -20.6), (14.40, 20.40, -19.75),
            (15.36, 21.36, -18.77), (16.32, 22.32, -18.19), (17.28, 23.28, -17.02),
            (18.24, 24.24, -16.29), (19.20, 25.20, -15.53), (19.66, 26.25, -15.39),
        )
        for x, z, minimum_height in ramp[:steps]:
            yield from self.steer_water(x, z, .77, True)
            yield from self.hold(.21)
            if self.f("player_y") < minimum_height:
                raise ValueError(f"missed the GLASSES ramp step near {z}")

    def play(self):
        yield from self.enter_glasses()
        yield from self.collect_arrow()
        yield from self.climb_glasses_ramp()
        self.checkpoint("returned to HUBBOT", ("HUBBOT",))


control = MonkeyGlasses().control
