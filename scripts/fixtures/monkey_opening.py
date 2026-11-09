"""Cross the original Monkey Madness entry and climb the five FirstUp ledges."""

from fixtures.temple_to_rope import TempleToRope


class MonkeyOpening(TempleToRope):
    def play(self):
        yield from self.hold(3)
        self.checkpoint("landed in Monkey Madness", ("APE",))
        yield from self.go(-35.4, 5.45, 5, .28)
        yield from self.go(-32.9, 5.45, 2, .23, jump=True)
        self.checkpoint("entered TOAPE", ("TOAPE",))
        yield from self.go(-28.05, 8.4, 2.4, .25)
        yield from self.go(-27.56, 14.4, 3, .25, jump=True)
        self.checkpoint("entered APEFACE", ("APEFACE",))
        yield from self.go(-27.67, 23.75, 4, .26)
        yield from self.go(-25.7, 25.49, 2, .26)
        yield from self.go(-19.85, 25.54, 3, .20)
        self.checkpoint("entered FIRSTUP", ("FIRSTUP",))
        yield from self.hold(.34)
        yield from self.aim(0)
        yield from self.steer_water(-18.08, 25.13, 1.05)

        # The ledges overlap vertically. Alternate sides of the shaft and
        # brake before each landing so the small pads can hold Max.
        for x, z, minimum_height, seconds in (
            (-16.48, 25.12, -6.65, .94), (-18.15, 26.08, -5.60, .96),
            (-16.49, 25.11, -4.75, .96), (-18.16, 26.08, -3.78, .96),
            (-16.49, 25.55, -2.90, .96),
        ):
            yield from self.steer_water(x, z, seconds, True)
            yield from self.hold(.14)
            if self.f("player_y") < minimum_height:
                raise ValueError(f"missed FirstUp ledge at {x}, {z}")
            self.checkpoint(f"landed on FirstUp ledge at {x}, {z}")
        yield from self.steer_water(-15.7, 25.55, .58)
        self.checkpoint("entered PLATRO", ("PLATRO",))
        if self.f("treasure") < 3 or self.f("player_y") < -2.8:
            raise ValueError("expected the upper portal and three original pearls")

    def control(self, frame):
        if frame.campaign is None:
            return ()
        self.frame = frame
        if self.row["level"] != "platter" or self.row["replay"] != "0":
            raise ValueError("expected original Monkey Madness gameplay")
        if self.f("lives") != 3:
            raise ValueError("lost a life in the Monkey Madness opening")
        return next(self.plan, None)


control = MonkeyOpening().control
