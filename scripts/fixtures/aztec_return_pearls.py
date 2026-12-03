"""Collect the spiral stair treasures and the high Swing Hall pearl."""
from fixtures.aztec_fling_floor import CircusFlingFloor, ENTITY_NAMES


class CircusReturnPearls(CircusFlingFloor):
    def climb_spiral(self):
        self.phase = "climbing the buffer hallway and spiral on the return"
        for x, z, seconds in ((30.64, 100.96, .92), (29.43, 98.92, 1.08),
                              (30.22, 97.31, .92), (33.01, 95.94, 1.43),
                              (33.01, 94.61, .73), (33.66, 93.56, .80), (34.73, 93.40, .59)):
            yield from self.drive(x, z, seconds)
        yield from self.drive(35.94, 92.97, .28, jump=True)
        yield from self.drive(35.94, 92.97, .85)
        initial = int(self.row["treasure"])
        steps = ((36.09, 93.03), (35.56, 91.29), (34.41, 89.59), (32.86, 88.38), (31.03, 87.9))
        for index, (x, z) in enumerate(steps):
            yield from self.drive(x, z, .65, jump=True)
            yield from self.drive(x, z, .65)
            if index in (2, 3):
                # Jump back from the higher tread to reach the preceding gem.
                px, pz = steps[index - 1]
                yield from self.drive(x + (px - x) * .38, z + (pz - z) * .38, .48)
                yield from self.drive(px, pz, .80, jump=True)
                yield from self.drive(px, pz, .30)
                yield from self.drive(x, z, .65, jump=True)
                yield from self.drive(x, z, .65)
            yield from self.drive(x, z, .75, jump=True)
            yield from self.drive(x, z, .35)
        if int(self.row["treasure"]) != initial + 5:
            raise ValueError("missed a spiral stair treasure")
        yield from self.drive(28.65, 87.78, 1.15)
        self.checkpoint("returned to the original butterfly room", ("BFLY",))

    def drive(self, x, z, seconds, **options):
        if self.room == "SWINGHAL" and (x, z, seconds) == (24.81, 36.57, 2.16):
            for _ in range(180):
                if self.f("player_y") > 14.1 and self.player_velocity("y") > 0:
                    break
                yield self.steering(24.75, 31.25)
            yield from super().drive(x, z, 2, maximum=6.1)
            return
        yield from super().drive(x, z, seconds, **options)


control = CircusReturnPearls().control
