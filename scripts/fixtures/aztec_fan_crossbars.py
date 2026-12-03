"""Use both fan settings to reach the Thwack crossbars and the pearl ring."""
from fixtures.aztec_fan_pearls import CircusFanPearls, ENTITY_NAMES


class CircusFanCrossbars(CircusFanPearls):
    crossbar_treasure = 5
    switch_delay = .65

    def drive(self, x, z, seconds, **options):
        if self.room == "FANBOUNC" and (x, z, seconds) == (48.26, 110.93, .82):
            yield from self.horizontal_fan_trip()
        yield from super().drive(x, z, seconds, **options)

    def horizontal_fan_trip(self):
        initial = int(self.row["treasure"])
        # The right switch alone sends Max up the shaft and onto the rail.
        for x, z, seconds in ((51.72, 110.93, .81), (51.72, 112.18, .95),
                              (49.88, 113, .88), (50, 122.17, 2.8)):
            yield from self.drive(x, z, seconds)
        for _ in range(450):
            if self.room == "THWACK" and self.f("player_y") > 12.72 and self.player_velocity("y") > 0:
                break
            yield self.steering(63.19, 122.17, maximum=5.7)
        for x, z, seconds, jump in (
            (63.19, 124.06, .95, False), (61.59, 124.06, .8, False),
            (64.78, 124.06, 1.25, False), (65.5, 124.06, .55, False),
            (65.78, 121.83, .32, True), (65.78, 121.83, .75, False),
            (65.78, 124.06, .32, True), (65.78, 124.06, .75, False),
            (60.60, 124.06, 2, False), (60.60, 121.83, .32, True),
            (60.60, 121.83, .75, False), (60.60, 124.06, .32, True),
            (60.60, 124.06, .75, False),
        ):
            yield from self.drive(x, z, seconds, jump=jump)
        yield from self.leave_crossbars()
        if self.room != "FANBOUNC" or int(self.row["treasure"]) != initial + self.crossbar_treasure:
            raise ValueError("failed to return from the crossbar treasures")
        yield from self.drive(48.32, 119.90, 1.12)
        yield from self.hold(.24, "ctrl")
        for x, z, seconds in ((48.32, 117.73, .94), (49.87, 116.90, .78), (49.97, 110.91, 3.9)):
            yield from self.drive(x, z, seconds)
        yield from self.hold(self.switch_delay)

    def leave_crossbars(self):
        for x, z, seconds in ((63.19, 124.06, 1.12), (63.19, 122.17, .95),
                              (63.19, 122.17, 2.2), (49.99, 122.16, 5)):
            yield from self.drive(x, z, seconds)


control = CircusFanCrossbars().control
