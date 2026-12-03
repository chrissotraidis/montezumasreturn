"""Collect the eight FIVEJUMP pearls before starting the timed Circus pads."""
import math

from fixtures.aztec_wind_treasure import CircusWindTreasure, ENTITY_NAMES
from fixtures.guard_fight import punch_guard


class CircusOpeningPearls(CircusWindTreasure):
    opening_seconds = 0
    align_return = False

    @property
    def t(self):
        # The initial pad sequence reads the original replay by stage time.
        return super().t - self.opening_seconds

    def open_four_pads(self):
        x, _, z, _ = self.xyzh()
        for index in range(49):
            angle = math.tau * index / 48
            yield from self.drive(1.61 + 3.65 * math.cos(angle), -65.58 + 3.65 * math.sin(angle),
                                  .23, jump=index % 4 < 2)
        for _ in range(5):
            yield from self.drive(x, z, .30, jump=True)
            yield from self.drive(x, z, .65)
        yield from self.hold(.6)
        self.opening_seconds = self.t
        yield from super().open_four_pads()

    def circular_steps(self):
        yield from self.aim(2.565)
        yield from self.hold(2)
        yield from super().circular_steps()

    def drive(self, x, z, seconds, **options):
        if (x, z, seconds) == (6.32, 11.235, .72):
            x, z, seconds = 6.30, 11.20, 2.1
        yield from super().drive(x, z, seconds, **options)
        if (x, z, seconds) == (6.32, 11.235, 1.68):
            self.align_return = True

    def aim(self, yaw, *args, **options):
        yield from super().aim(yaw, *args, **options)
        if self.align_return:
            self.align_return = False
            yield from super().drive(6.32, 11.27, 1.25)
            yield from super().aim(yaw, *args, **options)

    def hint(self, offset=0):
        if self.phase == "grabbing the high Fling rope":
            offset += .032
        return super().hint(offset)

    def fight_elevator_guard(self):
        while int(self.row["lives"]) > 0:
            lives = int(self.row["lives"])
            for keys in punch_guard(self, "SQGLEN", 30, gap=1.04, straight=True, attacks=("space", "shift")):
                if int(self.row["lives"]) < lives:
                    break
                yield keys
            else:
                self.checkpoint("defeated the elevator guard", ("SQUIRTUP",))
                return
            yield from self.return_from_checkpoint()

    def advance_to(self, z, seconds, **options):
        yield from super().advance_to(z, seconds + .5 if z == 68.11 else seconds, **options)


control = CircusOpeningPearls().control
