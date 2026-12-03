"""Collect the upper hall pearls and the last pearl on the tooth-door orbit."""
import math

from fixtures.monkey_second_tooth import orbit_object, orbit_position, orbit_rows
from fixtures.monkey_western_pearls import MonkeyWesternPearls, ENTITY_NAMES


class MonkeyPerfect(MonkeyWesternPearls):
    def drive(self, target, seconds, **options):
        if target == (-4.07, 28.86):
            yield from super().drive((-4.84, 27.16), 1.05)
            yield from super().drive((-4.86, 29.10), .82)
        if target == (21.61, 28.94):
            yield from self.upper_ropes()
            yield from super().drive((20.55, 28.84), 6.3)
        if target == (-58.08, 29.62) and self.phase == "collected the northwest orbit pearl":
            yield from super().drive((-59.85, 30.28), 1.15, jump=True, maximum=5.5)
            yield from super().drive((-58.08, 29.70), .85)
            return
        yield from super().drive(target, seconds, **options)

    def swing(self, center, z, speed):
        # Reverse the horizontal input above the rope axis to swing over it.
        x, y, _, _ = self.xyzh()
        target = center + 9 if y > 24.05 and x < center else center - 9
        return next(super().drive((target, z), .008, maximum=speed))

    def ready_to_release(self):
        return self.f("player_y") > 24.57 and float(self.frame.entities["PLAYER"][0]["vx"]) < -1

    def side_gem(self):
        for z in (24.85, 28.30):
            for _ in range(154):
                yield self.swing(13.14, z, 5.2)
            if z == 24.85:
                yield from self.drive((13.13, 24.85), .12, jump=True)
                yield from self.drive((13.13, 24.85), 1.0)
                yield from self.drive((13.13, 25.25), .21, jump=True)
                yield from self.drive((13.13, 25.25), .59)
        for _ in range(120):
            if self.ready_to_release():
                break
            yield self.swing(13.14, 28.30, 5.2)

    def upper_ropes(self):
        yield from self.drive((21.73, 28.30), 1.32, jump=True)
        yield from self.aim(-1.57)
        yield from self.drive((21.68, 28.30), .72)
        yield from self.wait_for(lambda: self.f("player_x") < 21.15, 1.6, "up")
        yield from self.hold(.20, "up", "ctrl")
        for center in (18.33, 15.62, 13.14, 10.43, 7.72, 5.01):
            initial = int(self.row["treasure"])
            for _ in range(360):
                if int(self.row["treasure"]) > initial and self.ready_to_release():
                    break
                yield self.swing(center, 28.30, 5.1)
            else:
                raise ValueError("missed an upper rope pearl")
            if center == 13.14:
                yield from self.side_gem()
            target = (center - 2.7, 28.30)
            yield from self.drive(target, .19, jump=True, maximum=5.3)
            for keys in self.drive(target, 1.05, maximum=5.3):
                if abs(self.f("player_x") - target[0]) < 1.05 and self.row["locomotion"] == "4":
                    break
                yield keys

    def hold(self, seconds, *keys):
        if self.phase == "at the north edge of the original orbit" and keys == ("up",):
            position = self.f("player_x"), self.f("player_z")
            platform = min(orbit_rows(self), key=lambda row: math.dist(orbit_position(row), position))
            initial = int(self.row["treasure"])
            for _ in range(220):
                x, z = orbit_object(self, platform["object"])
                if int(self.row["treasure"]) > initial:
                    break
                yield from self.drive((x, z - .14), .008, maximum=5.3)
            else:
                raise ValueError("missed the northwest orbit pearl")
            self.checkpoint("collected the northwest orbit pearl")
            return
        yield from super().hold(seconds, *keys)


control = MonkeyPerfect().control
