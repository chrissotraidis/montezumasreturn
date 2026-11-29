"""Play Dragonfly Dungeon's original dive to the next breathable surface."""

from fixtures.temple_to_rope import TempleToRope


class DragonflyDrain(TempleToRope):
    opening_pearls = 5

    def pitch_to(self, target, seconds):
        end = self.t + seconds
        while self.t < end:
            pitch = self.f("pitch")
            if pitch < target - .08:
                yield ("down",)
            elif pitch > target + .08:
                yield ("up",)
            else:
                yield ()

    def opening_drop(self):
        yield from self.hold(7.5)

    def play(self):
        # The stock opening fall takes Max straight into the pool.
        yield from self.opening_drop()
        self.checkpoint("splashed into Dragonfly Dungeon", ("HICHAIR",))
        if self.row["locomotion"] != "2" or self.f("treasure") != self.opening_pearls:
            raise ValueError(f"expected an underwater opening with {self.opening_pearls} pearls")
        # Underwater, Up/Down set pitch and Ctrl propels Max along that angle.
        yield from self.pitch_to(0, 2)
        self.phase = "swimming toward the drain opening"
        yield from self.wait_for(lambda: self.f("player_z") < 14.05, 9, "ctrl")
        self.checkpoint("at the drain opening")
        yield from self.pitch_to(-1.55, 2)
        self.phase = "diving into DRAIN"
        yield from self.wait_for(lambda: self.room == "DRAIN", 4, "ctrl")
        self.checkpoint("entered DRAIN")
        yield from self.wait_for(lambda: self.f("player_y") < -21.8, 12, "ctrl")
        self.checkpoint("reached depth of DRAIN passage")
        yield from self.pitch_to(0, 2)
        self.phase = "swimming from DRAIN into ARCH"
        yield from self.wait_for(lambda: self.room == "ARCH", 10, "ctrl")
        self.checkpoint("entered ARCH")
        self.phase = "swimming to the air shaft"
        yield from self.wait_for(lambda: self.f("player_z") < -4.25, 6, "ctrl")
        # Brake before changing pitch. Holding Ctrl through the turn carries
        # Max past the shaft before he can rise into it.
        yield from self.pitch_to(1.52, 1.95)
        self.phase = "ascending the air shaft"
        yield from self.wait_for(lambda: self.room == "DOME", 9, "ctrl")
        self.checkpoint("entered DOME through the air shaft")
        self.phase = "surfacing above DOME's water"
        yield from self.wait_for(lambda: self.f("air") > .99 and self.f("player_y") > -.25,
                                 8, "ctrl")
        self.checkpoint("replenished air at DOME surface", ("DOME",))
        if self.row["locomotion"] != "3":
            raise ValueError("expected the original surface swim mode")

    def control(self, frame):
        if frame.campaign is None:
            return ()
        self.frame = frame
        if self.row["level"] != "water" or self.row["replay"] != "0":
            raise ValueError("expected original Dragonfly Dungeon gameplay")
        if self.f("lives") != 3:
            raise ValueError("the swim did not retain the original three lives")
        return next(self.plan, None)


control = DragonflyDrain().control
