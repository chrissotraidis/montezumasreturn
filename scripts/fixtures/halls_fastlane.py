"""Cross the original Fastlane bridge into the normal Halls archer room.

Use halls_rooter.py's feedback options plus MONTE_ENTITY_ANONYMOUS_ROOM=ROOTER,FASTLANE.
"""

from fixtures.halls_rooter import HallsRooter


class HallsFastlane(HallsRooter):
    FAST_PIVOTS = (-74.462151, -82.962151, -91.462151)
    FAST_Z = -208.150848

    def fast_platforms(self, pivot, prediction):
        return self.orbit_platforms("FASTLANE", pivot, self.FAST_Z, .85, prediction)

    def approach_fastlane(self):
        for x, z, seconds in ((-63.41, -208.20, .97), (-66.26, -208.20, 1.22),
                              (-67.95, -208.16, .92)):
            yield from self.steer((x, z), seconds)
        self.checkpoint("reached the original Fastlane east ledge", ("FASTLANE",))

    def fast_pickup(self):
        deadline = self.t + 6
        pivot = self.FAST_PIVOTS[0]
        while self.t < deadline:
            obj, x, z = max(self.fast_platforms(pivot, .91), key=lambda row: row[1])
            if x > -72.35 and abs(z - self.FAST_Z) < .69:
                break
            yield from self.steer((-67.95, -208.16), .01)
        else:
            raise ValueError("no first original Fastlane pickup window")

        landing = self.t + .94

        def target():
            _, x, z = next(row for row in self.fast_platforms(pivot, max(0, landing - self.t))
                           if row[0] == obj)
            return x + .50, z

        yield from self.steer(target, .23, jump=True)
        for _ in range(8):
            yield from self.steer(target, .19)
        if self.f("player_y") < .18:
            raise ValueError("missed the first original Fastlane deck")
        self.checkpoint("boarded the first original Fastlane deck")
        return obj

    def fastlane_bridge(self):
        obj = yield from self.fast_pickup()
        pivots = self.FAST_PIVOTS
        z0 = self.FAST_Z

        for source, destination in zip(pivots, pivots[1:]):
            deadline = self.t + 12
            while self.t < deadline:
                sx, sz = self.deck_xz(obj)
                x, y, z, _ = self.xyzh()
                next_obj, dx, dz = max(self.fast_platforms(destination, .89),
                                       key=lambda row: row[1])
                if (sx < source - 1.34 and dx > destination + 1.99 and abs(dz - z) < 2.75
                        and x < sx - .48 and abs(z - sz) < .99 and .22 < y < .34):
                    break
                if y < -.32:
                    raise ValueError("fell off an original Fastlane deck")
                xoff, zoff = -.63, 0
                if source == pivots[1] and sx > source + .45 and sz < z0 - .55:
                    zoff = -.64
                if sx < source - .65 and sz < z0 - .70:
                    xoff, zoff = -1.03, -.55
                yield from self.steer(self.deck_xz(obj, xoff, zoff), .01)
            else:
                raise ValueError("missed an original Fastlane transfer window")

            obj = next_obj
            landing = self.t + .91
            zoff = max(-.82, min(.82, z - dz))

            def target():
                _, tx, tz = next(row for row in self.fast_platforms(destination,
                                                                   max(0, landing - self.t))
                                 if row[0] == obj)
                return tx + .68, tz + zoff

            # Commit west before correcting north. The original sweeping
            # bar briefly lifts Max at takeoff, leaving time to change Z.
            yield from self.steer((target()[0], z), .32, jump=True, maximum=4.65)
            for _ in range(6):
                yield from self.steer(target, .18, maximum=4.35)
            if self.f("player_y") < .18:
                raise ValueError("missed an original Fastlane deck transfer")
            self.checkpoint("landed on the next original Fastlane deck")

        deadline = self.t + 9
        while self.t < deadline:
            _, sz = self.deck_xz(obj)
            x, y, z, _ = self.xyzh()
            if x < -94.60 and abs(z - sz) < .65 and y > .18:
                break
            if y < -.32:
                raise ValueError("fell off the last original Fastlane deck")
            yield from self.steer(self.deck_xz(obj, -1.04), .01)
        else:
            raise ValueError("missed the original Fastlane exit window")
        yield from self.steer((-98.38, z), .23, jump=True)
        for _ in range(7):
            yield from self.steer((-98.38, z), .18)
        if self.f("player_x") > -97.8 or self.f("player_y") < .53:
            raise ValueError("missed the original Fastlane west shelf")
        self.checkpoint("landed on the original Fastlane west shelf")

    def leave_fastlane(self):
        yield from self.steer((-98.66, -208.23), .92)
        yield from self.steer((-101.27, -208.23), 1.23)
        self.checkpoint("crossed the original Fastlane bridge", ("OTOUND",))
        yield from self.steer((-104.25, -208.23), 1.23)
        self.checkpoint("reached the original cross guard", ("OUNDIE",))

    def play(self):
        yield from super().play()
        yield from self.approach_fastlane()
        yield from self.fastlane_bridge()
        yield from self.leave_fastlane()


control = HallsFastlane().control
