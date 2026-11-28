"""Open all three normal Aztec Circus launcher gates and reach SQUIRTUP.

Use aztec_circus_south.py's feedback settings and trace EASTARG and ELINK.
"""

from fixtures.aztec_circus_south import AztecCircusSouth


class AztecCircusEast(AztecCircusSouth):
    def reload_from_west(self):
        self.phase = "moving to the returned west ball"
        yield from self.drive(28.15, 105.49, .66)
        yield from self.drive(29.10, 109.90, 1.50)
        # The second shot returns down the ramp toward the west wall.
        yield from self.wait_for(lambda: self.t >= 267.15, 8)
        yield from self.push_ball_from_west()

    def push_ball_from_west(self, offset=0, align_seconds=.72):
        yield from self.drive(29.07, 111.09, .72)
        yield from self.drive(27.38, 111.08, .81)
        deadline = self.t + 5
        while self.t < deadline:
            bx, _, bz = self.entity_xyz("TOSSBLOK")
            if bz < 108.68:
                break
            yield self.steering(bx, bz - .55, maximum=1.65)
        else:
            raise ValueError("third reload alignment missed")
        self.checkpoint("aligned the west ball with the basket")
        yield from self.drive(26.30, 109.20, .76)
        _, _, bz = self.entity_xyz("TOSSBLOK")
        yield from self.drive(26.22, bz + offset, align_seconds)
        yield from self.push_into_basket()

    def push_into_basket(self):
        deadline = self.t + 8
        while self.t < deadline:
            bx, by, bz = self.entity_xyz("TOSSBLOK")
            if bx > 32.28 and by < -6.06:
                break
            vz = float(self.frame.entities["TOSSBLOK"][0]["vz"])
            aim = max(-.34, min(.34, 1.1 * (bz - 108.48) + .43 * vz))
            yield self.steering(bx + .95, bz + aim, maximum=1.7)
        else:
            raise ValueError("third ball did not enter the basket")
        self.checkpoint("third ball loaded")

    def fire_east(self):
        self.phase = "third launcher shot toward the east gong"
        if not self.active("ELINK"):
            raise ValueError("expected the east exit to start blocked")
        yield from self.drive(30.15, 108.55, .55)
        yield from self.drive(27.19, 105.68, 1.6)
        bx, by, bz = self.entity_xyz("TOSSBLOK")
        if abs(bx - 32.61) > .85 or abs(bz - 108.34) > 1.4 or by > -6.0:
            raise ValueError("third ball did not settle on the launcher")

        # The east gong peaks at the ball's X as the third shot reaches it.
        previous = self.entity_xyz("EASTARG")[0]
        deadline = self.t + 3
        while self.t < deadline:
            x, _, _ = self.entity_xyz("EASTARG")
            if x >= 29.62 > previous:
                break
            previous = x
            yield ()
        else:
            raise ValueError("east gong did not reach its firing phase")
        yield from self.drive(27.19, 106.57, .70)
        self.checkpoint("pressed the launcher switch a third time")
        if self.active("SHOTZONE"):
            raise ValueError("third switch press missed")
        yield from self.wait_for(lambda: not self.active("ELINK"), 6)
        self.checkpoint("the original ball struck the east gong", ("BASHOOT2",))

    def open_three_gates(self):
        yield from self.open_two_gates()
        yield from self.reload_from_west()
        yield from self.fire_east()

    def play(self):
        yield from self.open_three_gates()
        yield from self.enter_south_hall()
        yield from self.cross_south_hall()


control = AztecCircusEast().control
