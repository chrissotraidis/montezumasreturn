"""Earn every Circus treasure with the normal player clock and controls."""
import math

from fixtures.aztec_fan_crossbars import CircusFanCrossbars, ENTITY_NAMES


class PerfectCircus(CircusFanCrossbars):
    crossbar_treasure = 6
    switch_delay = 1.55

    def open_four_pads(self):
        for keys in super().open_four_pads():
            if self.room == "TURNCAN" and self.f("stage_seconds") >= 45.19:
                break
            yield keys
        initial = int(self.row["treasure"])
        for tick in range(140):
            if int(self.row["treasure"]) > initial:
                break
            yield self.steering(1.78, -55.84, jump=tick % 65 < 38, maximum=5)
        yield from self.drive(1.78, -57.9, 1.5)
        yield from self.hold(10)
        for tick in range(150):
            yield self.steering(1.78, -52.15, jump=tick % 66 < 39, maximum=5)
            if self.f("player_z") > -52.55:
                break
        for tick in range(480):
            if int(self.row["treasure"]) == initial + 2:
                break
            yield self.steering(1.78, -47.34, jump=tick % 66 < 39, maximum=5)
        else:
            raise ValueError("missed a rotating can gem")
        yield from self.drive(2.15, -42.1, 2.3)
        yield from self.drive(4.76, -42.03, 1.1)
        yield from self.aim(2.268)
        yield from self.hold(2.4)
        self.checkpoint("crossed the rotating can with both treasures", ("CIRFLIN2",))

    def drive(self, x, z, seconds, **options):
        if (x, z) == (8.75, -42.05) and self.room == "CIRFLIN2":
            yield from super().drive(5.83, -42.028, 1.2)
            yield from self.aim(2.536)
            for _ in range(400):
                arm = next(r for r in self.frame.entities[""] if r["object"] == "body:267")
                if math.hypot(float(arm["x"]) - 15.7494, float(arm["z"]) + 38.6432) < .09:
                    break
                yield ()
        yield from super().drive(x, z, seconds, **options)

    def disk_height(self):
        return float(next(r["y"] for r in self.frame.entities[""] if r["object"] == "body:299"))

    def cross_on_disk(self, far_z):
        previous = self.disk_height()
        for _ in range(1500):
            y = self.disk_height()
            if y > previous and y > -8:
                break
            previous = y
            yield ()
        yield from self.drive(24.79, -10.26, .45, jump=True)
        yield from self.drive(24.79, -10.26, .65)
        for _ in range(900):
            if self.f("player_y") > -4.1:
                break
            yield self.steering(24.79, -10.26)
        yield from self.drive(24.79, far_z, .55, jump=True)
        yield from self.drive(24.79, far_z, 1.7)

    def wait_for_basket(self):
        yield from self.drive(24.77, -7.04, 1.45)
        yield from self.cross_on_disk(-15.38)
        yield from self.drive(24.79, -13.29, .95)
        yield from self.cross_on_disk(-6.64)
        yield from self.drive(21.72, -6.63, 1.22)
        yield from super().wait_for_basket()

    def leave_crossbars(self):
        yield from self.drive(64.9, 124.06, 1.65)
        for _ in range(450):
            pogo = next(r for r in self.frame.entities[""] if r["object"] == "body:106")
            if math.hypot(float(pogo["x"]) - 64.8655, float(pogo["z"]) - 129.8374) < .06:
                break
            yield ()
        initial = int(self.row["treasure"])
        for tick in range(340):
            yield self.steering(65.14, 128.92, jump=tick < 46, maximum=6)
            if int(self.row["treasure"]) > initial:
                break
        yield from self.drive(65.14, 128.92, 1.45)
        for x, z, seconds, jump in ((64.96, 128.62, .44, False), (63.19, 126.72, .28, True),
                                    (63.19, 126.72, .85, False), (63.19, 126.38, .50, False),
                                    (63.19, 122.17, .45, True), (63.19, 122.17, 1.17, False),
                                    (49.99, 122.16, 4.4, False)):
            yield from self.drive(x, z, seconds, jump=jump)

    def cross_butterfly_on_return(self):
        self.phase = "crossing the original butterfly bridge in reverse"
        pressed = self.t
        yield from self.drive(27.35, 85.07, 1.60)
        yield from self.wait_for(lambda: self.t >= pressed + 2.48, 2)
        yield from self.advance_to(83.32, 1.62, jump=True)
        # Stay on the south board as it folds. Both raised tips can now be
        # reached on foot, with enough height for a running jump to the bank.
        for _ in range(450):
            wing = max((r for r in self.frame.entities["BFLIES"] if r["z"] and 77.8 < float(r["z"]) < 82.4),
                       key=lambda r: float(r["z"]))
            z = float(wing["z"])
            if z < 78.65 and float(wing["y"]) > .67:
                break
            yield self.steering(27.36, 78.3 + (z - 78.3) * 1.45, maximum=5.7)
        for z, seconds, jump in ((78.30, .65, False), (78.30, .42, True), (78.30, .65, False),
                                 (75.59, .38, True), (75.59, .76, False), (75.59, .42, True),
                                 (75.59, .65, False), (76, .55, False)):
            yield from self.drive(27.36, z, seconds, jump=jump)
        yield from self.aim(0)
        for _ in range(50):
            if self.f("player_z") < 75.22:
                break
            yield self.steering(27.36, 67.8, maximum=8)
        for tick in range(145):
            yield self.steering(27.36, 66.8, maximum=8, jump=tick < 52)
        if self.f("player_y") < -1.5:
            raise ValueError("missed the butterfly bridge's north bank")
        for x, z, seconds in ((27.52, 66.66, .66), (26.64, 65, .88), (26.63, 61.77, 1.22),
                              (31.89, 61.74, 1.71), (33.56, 61.60, .72), (33.55, 59.10, 1)):
            yield from self.drive(x, z, seconds)
        self.checkpoint("returned to the original arm swings", ("BIGSWING",))


control = PerfectCircus().control
