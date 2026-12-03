"""Take the western Hub loop for the SEMICIRC and WAXON pearls."""
from fixtures.monkey_uphead_pearls import MonkeyUpheadPearls, ENTITY_NAMES


class MonkeyWesternPearls(MonkeyUpheadPearls):
    def deck(self, number):
        row = next(e for e in self.frame.entities[""] if e["object"] == f"body:{number}")
        return float(row["x"]), float(row["z"])

    def cross_radial_beams(self):
        for x, z, seconds in ((26.4, 29.2, 1.4), (27.96, 30.2, 1.2), (30.7, 30.2, 2),
                              (33.6, 30.2, 1.5), (34.6, 31.5, 1), (34.6, 35.9, 1.85),
                              (37.45, 36.15, 1.6)):
            yield from self.hold(.18)
            yield from self.hold(.16, "ctrl")
            yield from self.drive((x, z), seconds, jump=True)
        yield from self.aim(.26)
        yield from self.drive((37.05, 36.4), 1.1)
        yield from self.wait_for(lambda: self.f("player_x") >= 38.68, 1.5, "up", "x")
        yield from self.hold(.90, "up", "x", "ctrl")
        x, _, z, _ = self.xyzh()
        beam_z = (x + z - 10.30) / 2
        yield from self.drive((beam_z + 10.30, beam_z), .90)
        for x, z, jump in ((41.79, 31.53, False), (41.79, 31.53, True),
                           (42.91, 28.78, True), (42.91, 28.78, True), (46.11, 28.75, False),
                           (42.91, 28.78, False), (41.81, 25.73, True),
                           (41.81, 25.73, True), (43.61, 23.97, False)):
            yield from self.hold(.17)
            yield from self.drive((x, z), 1.4, jump=jump)
        yield from self.drive((42.85, 67.56 - 42.85), 1.1)
        yield from self.aim(-1.57)
        yield from self.hold(.15)
        yield from self.hold(.13, "up", "x")
        yield from self.hold(.96, "up", "x", "ctrl")
        yield from self.drive((38.55, 21.87), .85)

    def cross_waxoff(self):
        for x, z, seconds in ((37.75, 20.2, 1.1), (37.75, 17.2, 1.4), (37.76, 14, 1.45),
                              (38.6, 12, 1.25), (41.6, 11.45, 1.6)):
            yield from self.drive((x, z), seconds)
        previous = self.f("player_y")
        for _ in range(700):
            height = self.f("player_y")
            if height < -5.9 and height < previous:
                break
            previous = height
            yield ()
        yield from self.drive((39.04, 11.30), 1.1, jump=True, maximum=5.4)
        yield from self.drive((39.03, -24.85), 12)
        yield from self.wait_for(lambda: self.deck(94)[1] < -24.7, 15)
        yield from self.drive(lambda: self.deck(94), .93, jump=True)
        for _ in range(900):
            x, z = self.deck(94)
            if x < 37.2 and z < -25.7:
                break
            yield from self.drive((x, z), .026)
        yield from self.drive((32.5, -26.6), 1.3, jump=True, maximum=5.4)

    def cross_waxon(self):
        yield from self.drive((32.55, -25.65), 1)
        yield from self.aim(-1.57)
        yield from self.wait_for(lambda: self.f("player_x") < 31.02, 1.5, "up")
        yield from self.drive((26.36, -24.13), 1.35, jump=True, maximum=5.5)
        yield from self.drive((24.11, -24.13), 1.18)
        yield from self.drive((25.85, -25.85), .57, maximum=5.3)
        yield from self.drive((24.02, -25.85), .58, jump=True, maximum=5.3)
        for _ in range(200):
            if self.deck(186)[0] < 21.15 and self.f("player_x") < 21.6:
                break
            yield from self.drive(lambda: self.deck(186), .008, maximum=5.5)
        yield from self.drive(lambda: self.deck(185), 1.32, jump=True, maximum=5.4)
        for _ in range(1500):
            x, z = self.deck(185)
            if x < 14.7 and z < -26.5:
                break
            yield from self.drive((x, z), .008)
        for x, z, seconds, jump in ((12.47, -27.10, 1.95, False), (12.48, -25.15, .55, False),
                                    (14.51, -25.01, .66, True), (14.46, -27.1, .71, False)):
            yield from self.drive((x, z), seconds, jump=jump, maximum=5.45)
        for _ in range(1200):
            x, z = self.deck(185)
            if 13.9 < x < 14.6 and z > -24.4 and self.f("player_z") > -25.3:
                break
            yield from self.drive((x, z), .008, maximum=5.2)
        yield from self.drive((13.43, -22), 1.25, jump=True, maximum=5.4)

    def cross_leftrite(self):
        yield from self.drive((13.43, -20.75), .70)
        for keys in self.drive((13.43, -20.75), 22):
            if self.deck(102)[1] <= -18.8:
                break
            yield keys
        yield from self.drive((13.43, -19.3), .86, jump=True, maximum=5.2)
        for _ in range(800):
            _, z = self.deck(102)
            if z > -3.75:
                break
            # The openings alternate between the two sides of the float.
            if z < -17.4 or -12.8 < z < -10.4 or z > -6.1:
                x = 13.15
            elif -16.5 < z < -14.2 or -9.4 < z < -7:
                x = 15.4
            else:
                x = 14.31
            yield from self.drive((x, z), .008, maximum=5.4)
        yield from self.drive((17.35, -2.71), 1.1, jump=True, maximum=5.4)

    def return_from_longpoke(self):
        yield from self.drive((18.10, -2.68), .8)
        for keys in self.drive((18.36, -2.70), 58):
            if self.platform_positions()[2] < -1.94:
                break
            yield keys
        yield from self.drive(lambda: (21.48, self.platform_positions()[2]), 1.18,
                              jump=True, maximum=5.4)
        yield from self.ride_and_transfer(2, 1)
        yield from self.ride_and_transfer(1, 0)
        # Leave the northbound floater as the lift descends to meet it.
        for _ in range(4000):
            z = self.platform_positions()[0]
            keys = list(next(self.drive((21.8, z), .008, maximum=5.3)))
            if int(self.row["tick"]) % 60 < 28:
                keys.append("ctrl")
            yield keys
        for tick in range(155):
            target = (21.02, 19.14) if tick < 55 else (24.15, 19.41)
            keys = list(next(self.drive(target, .008, maximum=5.3)))
            if 15 < tick < 43 or 55 < tick < 111:
                keys.append("ctrl")
            yield keys
            if self.f("player_x") > 23.5 and self.f("player_y") > -7.15:
                break
        yield from self.drive((24.48, 19.50), .55)
        yield from self.wait_for(lambda: self.f("player_y") > 2.15, 14)
        yield from self.drive((24.47, 21.92), 1.20, jump=True)
        yield from self.drive((24.46, 24.14), 1.03)
        yield from self.drive((24.46, 26.96), 1.39)

    def return_lava(self):
        initial = int(self.row["treasure"])
        yield from self.drive((23.50, 28.05), .797)
        yield from self.cross_radial_beams()
        yield from self.cross_waxoff()
        yield from self.cross_waxon()
        if int(self.row["treasure"]) != initial + 10:
            raise ValueError("missed a western loop pearl")
        yield from self.cross_leftrite()
        yield from self.return_from_longpoke()
        self.checkpoint("returned to the Hub with ten western pearls", ("HUB",))
        yield from super().return_lava()


control = MonkeyWesternPearls().control
