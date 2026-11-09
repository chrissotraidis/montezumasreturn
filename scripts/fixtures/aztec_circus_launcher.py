"""Play the normal Aztec Circus through the original west gong puzzle.

Use aztec_circus.py's feedback settings and include BFZONE,BFLIES,TOSSBLOK,
TOSSCART,WESTARG,WLINK,SHOTZONE in --entity-ids for the launcher route.
"""

from fixtures.aztec_circus import AztecCircus


class AztecCircusLauncher(AztecCircus):
    def entity_xyz(self, entity):
        for row in self.frame.entities.get(entity, ()):
            if row["x"] and row["active"] == "1":
                return tuple(float(row[k]) for k in ("x", "y", "z"))
        raise ValueError(f"missing original live transform for {entity}")

    def butterfly_to(self, z, *, jump=False, seconds=2):
        start = self.t
        while self.f("player_z") < z:
            if self.t - start > seconds or self.f("player_y") < -2.7:
                raise ValueError(f"missed butterfly wing before z={z}")
            yield self.steering(27.34, z + 1, jump=jump and self.t - start < .26)

    def butterfly(self):
        self.phase = "north butterfly switch"
        yield from self.drive(28.46, 65.91, 1.05)
        if self.active("BFZONE"):
            raise ValueError("did not press the original butterfly switch")
        pressed = self.t - .25
        self.checkpoint("pressed the butterfly bridge switch", ("BFLY",))
        yield from self.drive(27.31, 68.31, 1.30)
        yield from self.wait_for(lambda: self.t >= pressed + 1.99, 1.5)
        yield from self.butterfly_to(68.69)
        yield from self.butterfly_to(73.14, jump=True)
        self.checkpoint("landed on the first butterfly wing")
        yield from self.butterfly_to(77.50, jump=True)
        yield from self.butterfly_to(81.06, jump=True)
        self.checkpoint("reached the far butterfly wing")
        yield from self.butterfly_to(85.83, jump=True)
        yield from self.drive(27.63, 86.21, .45)
        self.checkpoint("crossed the butterfly bridge")
        if self.f("player_y") < -2:
            raise ValueError("missed the butterfly bridge far ledge")

        self.phase = "ramp and stone steps toward the launcher"
        yield from self.drive(28.40, 87.82, .78)
        yield from self.drive(31.27, 87.85, 1.25)
        self.checkpoint("entered the spiral stone ramp", ("QSPIRE",))
        yield from self.drive(34.32, 89.43, 1.34)
        yield from self.drive(35.58, 92.47, 1.25)
        yield from self.drive(33.01, 95.94, 1.65)
        self.checkpoint("reached the buffer hallway", ("BUFTRICK",))
        yield from self.drive(30.22, 97.31, 1.10)
        yield from self.drive(29.43, 98.92, .92)
        yield from self.drive(30.64, 100.96, 1.08)
        yield from self.drive(32.60, 102.85, 1.18)
        self.checkpoint("arrived at the original ball launcher", ("BASHOOT2",))

    def load_launcher(self):
        self.phase = "moving the original launcher ball"
        yield from self.drive(32.60, 104.91, .92, jump=True)
        yield from self.drive(30.14, 106.67, 1.2)
        yield from self.drive(30.07, 111.82, 1.73)
        yield from self.drive(31.28, 111.78, .70)
        self.checkpoint("behind the launcher ball")
        deadline = self.t + 5
        while self.t < deadline:
            bx, by, bz = self.entity_xyz("TOSSBLOK")
            if bz < 108.68:
                break
            yield self.steering(bx, bz - .55, maximum=1.70)
        else:
            raise ValueError("could not move the ball beside the launcher basket")
        self.checkpoint("aligned the launcher ball along the loading groove")
        yield from self.drive(29.94, 109.30, .80)
        _, _, bz = self.entity_xyz("TOSSBLOK")
        yield from self.drive(30.00, bz, .52)
        deadline = self.t + 5
        while self.t < deadline:
            bx, by, bz = self.entity_xyz("TOSSBLOK")
            if bx > 32.26 and by < -6.04:
                break
            yield self.steering(bx + .95, bz, maximum=1.8)
        else:
            raise ValueError("ball did not enter the original launcher basket")
        yield from self.drive(30.20, 108.57, .62)
        yield from self.hold(.30)
        bx, by, bz = self.entity_xyz("TOSSBLOK")
        self.checkpoint(f"launcher ball seated near ({bx:.2f}, {by:.2f}, {bz:.2f})")
        if abs(bx - 32.61) > .85 or abs(bz - 108.34) > 1.4 or by > -6.0:
            raise ValueError("original ball did not settle on the launcher")

    def fire_launcher(self):
        self.phase = "original launcher fire switch"
        if not self.active("WLINK"):
            raise ValueError("expected the west exit to start blocked")
        yield from self.drive(27.19, 105.68, 1.60)
        # The ball reaches the gong roughly 2.4 s after the switch. The
        # descending X crossing aligns that hit near the gong's west limit.
        previous = self.entity_xyz("WESTARG")[0]
        deadline = self.t + 3
        while self.t < deadline:
            x, _, _ = self.entity_xyz("WESTARG")
            if x <= 35.90 < previous:
                break
            previous = x
            yield ()
        else:
            raise ValueError("west gong did not reach its firing phase")
        yield from self.drive(27.19, 106.57, .70)
        self.checkpoint("pressed the launcher switch")
        if self.active("SHOTZONE"):
            raise ValueError("original launcher switch did not activate")
        yield from self.wait_for(lambda: not self.active("WLINK"), 6)
        self.checkpoint("the original ball struck the west gong", ("BASHOOT2",))

    def play(self):
        yield from super().play()
        yield from self.butterfly()
        yield from self.load_launcher()
        yield from self.fire_launcher()


control = AztecCircusLauncher().control
