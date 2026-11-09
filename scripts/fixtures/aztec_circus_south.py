"""Open both launcher gates and reach the original elevator room in Aztec Circus.

Use aztec_circus.py's feedback settings. In addition to the launcher route
entities, trace SOUTARG and SLINK.
"""

from fixtures.aztec_circus_launcher import AztecCircusLauncher


class AztecCircusSouth(AztecCircusLauncher):
    def reload_from_east(self):
        self.phase = "moving to the returned launcher ball"
        for x, z, seconds in ((28.17, 105.50, .65), (32.68, 105.60, 1.42),
                              (36.42, 105.85, 1.32)):
            yield from self.drive(x, z, seconds, jump=x == 32.68)
        # The first shot leaves the ball rolling across the east slope.
        yield from self.wait_for(lambda: self.t >= 241.8, 10)
        for x, z, seconds in ((38.00, 108.30, 1.15), (38.71, 110.75, 1.05),
                              (37.56, 110.75, .72)):
            yield from self.drive(x, z, seconds)
        self.checkpoint("behind the returned east ball")
        deadline = self.t + 5
        while self.t < deadline:
            bx, _, bz = self.entity_xyz("TOSSBLOK")
            if bz < 108.67:
                break
            yield self.steering(bx, bz - .55, maximum=1.7)
        else:
            raise ValueError("could not align the returned ball")
        self.checkpoint("aligned the returned ball for reloading")
        yield from self.drive(38.67, 109.40, .80)
        _, _, bz = self.entity_xyz("TOSSBLOK")
        yield from self.drive(38.67, bz, 1.28)
        self.checkpoint("centered beside the returned ball")

        # Push from the east, correcting for the live ball's sideways roll.
        deadline = self.t + 6
        while self.t < deadline:
            bx, by, bz = self.entity_xyz("TOSSBLOK")
            if bx < 32.94 and by < -6.04:
                break
            vz = float(self.frame.entities["TOSSBLOK"][0]["vz"])
            aim = max(-.38, min(.38, 1.1 * (bz - 108.51) + .45 * vz))
            yield self.steering(bx - .95, bz + aim, maximum=1.7)
        else:
            raise ValueError("could not reload the original basket from the east")
        self.checkpoint("reloaded the original basket")

    def fire_south(self):
        self.phase = "second launcher shot toward the south gong"
        if not self.active("SLINK"):
            raise ValueError("expected the south exit to start blocked")
        for x, z, seconds in ((34.56, 108.63, .58), (34.54, 105.58, 1.15),
                              (30.55, 105.49, 1.50), (27.19, 105.67, 1.35)):
            yield from self.drive(x, z, seconds)
        bx, by, bz = self.entity_xyz("TOSSBLOK")
        if abs(bx - 32.61) > .85 or abs(bz - 108.34) > 1.4 or by > -6.0:
            raise ValueError("second shot's ball did not settle on the launcher")
        self.checkpoint("south gong shot approach")

        # The west and south targets need different timing on the same launcher.
        previous = self.entity_xyz("SOUTARG")[0]
        deadline = self.t + 3
        while self.t < deadline:
            x, _, _ = self.entity_xyz("SOUTARG")
            if x >= 35.55 > previous:
                break
            previous = x
            yield ()
        else:
            raise ValueError("south gong did not reach its firing phase")
        yield from self.drive(27.19, 106.57, .70)
        self.checkpoint("fired the second loaded shot")
        if self.active("SHOTZONE"):
            raise ValueError("second fire switch press missed")
        yield from self.wait_for(lambda: not self.active("SLINK"), 6)
        self.checkpoint("the original ball struck the south gong", ("BASHOOT2",))

    def enter_south_hall(self):
        self.phase = "south gate and raised threshold"
        for x, z, seconds in ((28.17, 105.50, .65), (28.10, 112.50, 2.2),
                              (29.10, 126.70, 4.0), (32.63, 139.70, 5.1),
                              (32.61, 140.49, 1.0)):
            yield from self.drive(x, z, seconds)
        yield from self.drive(32.61, 143.00, 1.3, jump=True)
        yield from self.drive(32.61, 146.56, 1.5)
        self.checkpoint("crossed the south gate into the original hall", ("BSHALL",))

    def cross_south_hall(self):
        self.phase = "south hall step and bend"
        yield from self.drive(34.84, 146.90, 1.0)
        yield from self.drive(36.40, 147.20, 1.25, jump=True)
        # Follow the bend around the right-hand wall before aiming at the door.
        for x, z, seconds in ((37.50, 148.52, .98), (38.39, 148.02, .65),
                              (38.87, 147.12, .73), (39.65, 147.12, .85)):
            yield from self.drive(x, z, seconds)
        self.checkpoint("entered the original elevator room", ("SQUIRTUP",))

    def open_two_gates(self):
        yield from super().play()
        yield from self.reload_from_east()
        yield from self.fire_south()

    def play(self):
        yield from self.open_two_gates()
        yield from self.enter_south_hall()
        yield from self.cross_south_hall()


control = AztecCircusSouth().control
