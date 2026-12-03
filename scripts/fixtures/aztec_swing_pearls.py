"""Collect the BIGSWING ring and climb back on its lower reentry spinner."""
from fixtures.aztec_launcher_pearls import CircusLauncherPearls, ENTITY_NAMES


class CircusSwingPearls(CircusLauncherPearls):
    returning_to_rope = False

    def lower_spinner(self):
        row = next(e for e in self.frame.entities[""] if e["object"] == "body:96")
        return float(row["y"]), float(row["z"])

    def finish_reverse_swings(self):
        yield from self.drive(38.05, 37.46, 2.5)
        for _ in range(10):
            yield from self.drive(38.05, 37.46, .29, jump=True)
            yield from self.drive(38.05, 37.46, .68)
        yield from self.drive(34.78, 36.28, 1.1)
        for _ in range(1200):
            height, z = self.lower_spinner()
            if height < -7.9:
                break
            yield self.steering(34.78, z, maximum=4.4)
        for tick in range(1500):
            height, z = self.lower_spinner()
            roller_height, _ = self.swing("roller")
            if tick > 170 and 35.7 < z < 37.22 and height > -3.06 and roller_height < -1.7:
                break
            yield self.steering(33.56, z + .79, jump=tick < 30, maximum=5.3)
        else:
            raise ValueError("missed the reentry spinner transfer")
        yield from self.follow_swing("roller", -.55, 1.12, jump=.36, maximum=5.4)
        yield from self.transfer("roller", "spinner", 3.36, .59)
        yield from super().finish_reverse_swings()

    def aim(self, yaw, *args, **options):
        align = self.align_return
        yield from super().aim(yaw, *args, **options)
        if align:
            self.returning_to_rope = True
            yield from self.drive(6.24, 11.21, 1.25)
            yield from super().aim(yaw, *args, **options)

    def hint(self, offset=0):
        if self.returning_to_rope:
            offset += .016
        return super().hint(offset)


control = CircusSwingPearls().control
