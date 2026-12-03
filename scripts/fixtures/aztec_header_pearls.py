"""Traverse Header's pearl rope and return with the original west key."""
from fixtures.aztec_circus import AztecCircus
from fixtures.aztec_swing_pearls import CircusSwingPearls, ENTITY_NAMES


class CircusHeaderPearls(CircusSwingPearls):
    def wait_for(self, predicate, seconds, *keys):
        if self.phase == "grabbed the original horizontal rope" and keys == ("x",):
            for x in (1.81, .81, -.19, -1.19, -2.19, -3.19, -4.19, -5.19, -.01):
                yield from self.drive(x, 1.03, 3.45)
        yield from super().wait_for(predicate, seconds, *keys)

    def cross_fling(self):
        # George follows Max into Header during the longer rope crossing.
        yield from self.drive(-.14, 7.02, .5)
        yield from self.drive(5.55, 7.05, 1.9)
        yield from self.drive(5.55, 10.62, 1.5)
        yield from AztecCircus.cross_fling(self)

    def load_returned_ball(self):
        yield from self.drive(28.15, 105.49, .66)
        for _ in range(565):
            x, y, z = self.entity_xyz("TOSSBLOK")
            if x < 29 and abs(z - 109.4) < .44 and y < -5.6:
                break
            yield ()
        else:
            raise ValueError("west shot did not return to the loading floor")
        yield from self.drive(29.1, 109.90, 1.7)
        yield from self.push_ball_from_west(offset=-.48, align_seconds=1.55)
        yield from self.drive(30.30, 110, .75)
        yield from self.drive(34.56, 110, 1.4)

    def push_into_basket(self):
        for _ in range(1100):
            x, y, z = self.entity_xyz("TOSSBLOK")
            if x > 32.28 and y < -6.06:
                return
            correction = max(-.32, min(.32, (z - 108.48) * .8))
            behind = 1.15 if self.f("player_x") > x - .34 or abs(self.f("player_z") - z) > .5 else .64
            yield self.steering(x - behind, z + correction, maximum=2.5)
        raise ValueError("lost contact with the launcher ball")

    def ride_roller(self):
        lives = int(self.row["lives"])
        try:
            yield from super().ride_roller()
        except ValueError:
            if self.room != "ROLLERM" or int(self.row["lives"]) >= lives:
                raise
            yield from self.hold(.4)
            yield from self.aim(2.803)
            yield from super().ride_roller()

    def lower_cage(self):
        lives = int(self.row["lives"])
        yield from self.drive(-28.48, 122.15, 1.58)
        yield from self.drive(-25.38, 124.02, 1.44)
        yield from self.aim(0)
        yield from self.wait_for(lambda: self.entity_xyz("LAGLEN")[0] > -28.3, 7)
        for _ in range(750):
            if int(self.row["lives"]) < lives:
                break
            yield self.steering(-19.35, 117.2, maximum=4.5)
        yield from self.drive(5.4, 122.12, 1)
        yield from self.drive(7, 122.12, 2)
        yield from self.wait_for(lambda: self.cage_y() < .59, 25)
        yield from self.hold(3.2)
        yield from self.drive(4.04, 122.10, 1.1)
        yield from self.cross_lava_gap_from_east()


control = CircusHeaderPearls().control
