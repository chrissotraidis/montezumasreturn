"""Return with the original east OCTKEY through NJ, CIRCA and VENT."""

import math

from fixtures.dragonfly_east import DragonflyEastRoute


CIRCA_SPIKE_Y = (11.1185, 6.1185, 1.1185, -3.8815, 21.1185, 16.1185)


class DragonflyEastReturnRoute(DragonflyEastRoute):
    def return_to_joint(self):
        self.checkpoint("at the original TOKEY1 return corridor", ("TOKEY1",))
        for x, z, seconds in ((68.32, -83.73, 1.95), (65.15, -82.77, 1.29),
                              (62.13, -81.29, 1.14), (59.68, -79.73, 1.13),
                              (58.33, -77.73, 1.10), (58.29, -73.94, 1.42),
                              (58.29, -73.02, .93)):
            yield from self.steer((x, z), seconds)
        if self.room == "TOKEY1":
            yield from self.steer((58.29, -73.02), 1.25, jump=True)
        self.checkpoint("returned to the original high NJ shelf", ("NJ",))

        self.phase = "drop from the NJ shelf into the original pool"
        yield from self.steer((60.53, -71.70), 1.13)
        yield from self.steer((60.57, -66.32), 1.85)
        end = self.t + 8
        while self.t < end and self.f("player_y") > -17.50:
            yield from self.step_off_nj_shelf()
        yield from self.wait_for(lambda: self.row["locomotion"] in ("2", "3"), 3)
        self.checkpoint("dropped into the original NJ pool")
        if self.row["locomotion"] == "3":
            yield from self.hold(.46, "ctrl", "up")
        self.phase = "swim underwater to the original NJ return pad"
        yield from self.swim_to(50.77, -18.85, -45.72, 16, .50,
                                lambda: self.f("player_z") > -46.00)
        yield from self.swim_to(50.77, -17.09, -45.73, 8, .40,
                                lambda: self.row["locomotion"] == "3"
                                and self.f("player_y") > -18.30)
        yield from self.aim(0)
        self.checkpoint("surfaced before the original NJ return pad")
        self.phase = "jump onto the original NJ return bumper"
        yield from self.jump_nj_return_bumper()
        if not self.bounced(50.77, -17.732, -42.873):
            raise ValueError("did not jump onto the original NJ return pad")
        self.checkpoint("original NJ bumper launched the return")
        yield from self.steer((50.77, -38.10), 2.23, maximum=4.45)
        yield from self.steer((50.77, -37.43), 1.05)
        yield from self.steer((50.77, -36.30), 1.28, jump=True)
        self.checkpoint("returned to original JOINT", ("JOINT",))

    def step_off_nj_shelf(self):
        yield from self.steer((56.83, -56.09), .026)

    def jump_nj_return_bumper(self):
        for keys in self.steer_water(50.77, -42.873, 2.1, True):
            if self.bounced(50.77, -17.732, -42.873):
                return
            yield keys
        # Release jump and back off the raised edge so Max can take off
        # while still moving on the surface instead of pressing into it.
        for takeoff in (-46.24, -46.62, -46.00):
            yield from self.steer_water(50.76, takeoff, .99)
            yield from self.hold(.16, "up")
            for keys in self.steer_water(50.77, -42.873, 1.6, True):
                if self.bounced(50.77, -17.732, -42.873):
                    return
                yield keys

    def reach_circa_middle(self):
        self.phase = "follow the original JOINT east dogleg"
        for x, z, seconds in ((50.82, -28.05, 2.72), (50.95, -23.82, 1.55),
                              (53.61, -22.51, 1.17), (55.95, -19.90, 1.20),
                              (58.36, -17.93, 1.16), (59.90, -16.63, .85),
                              (60.23, -15.04, 1.06)):
            yield from self.steer((x, z), seconds)
        if self.room == "JOINT":
            yield from self.steer((60.23, -15.04), 1.20, jump=True)
        self.checkpoint("entered original CIRCA from JOINT", ("CIRCA",))
        yield from self.hold(.56)
        if self.row["locomotion"] == "2":
            yield from self.pitch_to(1.52, 1.65)
            yield from self.wait_for(lambda: self.row["locomotion"] == "3"
                                     and self.f("air") > .99, 6, "ctrl")
        yield from self.aim(0)
        self.phase = "swim to the original CIRCA bank"
        yield from self.steer_water(56.88, -13.28, 1.30)
        for keys in self.steer_water(56.88, 2.36, 13.0):
            if self.row["locomotion"] == "2":
                break
            yield keys
        if self.row["locomotion"] == "2":
            # The surface slopes downward near the north wall. Once Max
            # dives there, use the underwater heading controls to finish
            # the crossing instead of continuing to hold a surface input.
            yield from self.swim_to(56.88, -8.7, 1.70, 15, .50,
                                    lambda: self.f("player_z") > 1.30)
            yield from self.swim_to(56.88, -6.9, 2.10, 7, .46,
                                    lambda: self.row["locomotion"] == "3"
                                    and self.f("player_z") > 1.6)
            yield from self.aim(0)
            yield from self.steer_water(56.88, 2.13, .62)
        self.checkpoint("reached the original CIRCA bank from the water")
        yield from self.aim(-math.pi / 2)
        yield from self.steer((56.88, 7.32), 3.20, jump=True)
        self.checkpoint("jumped sideways onto the original dry CIRCA bank")
        if self.row["locomotion"] != "1" or self.f("player_z") < 5:
            raise ValueError("did not climb out of the original CIRCA pool")
        yield from self.steer((59.62, 7.40), 1.12)
        yield from self.aim(0)
        self.phase = "jump onto the original sloping CIRCA launch pad"
        end = self.t + 2.8
        while self.t < end and self.velocity("vy") < 11:
            yield from self.steer((59.62, 5.30), .026, jump=True, maximum=4.40)
        if self.velocity("vy") < 11:
            raise ValueError("did not contact the original CIRCA bumper")
        yield from self.steer((59.72, -5.40), 3.45, maximum=5.90)
        self.checkpoint("landed on the original CIRCA intermediate platform")
        if self.f("player_y") < -3.10:
            raise ValueError("missed the original CIRCA intermediate platform")

    def circa_spike(self, index):
        return next(e for e in self.frame.entities[f"SPIKE{index}"]
                    if e["home_room"] == "CIRCA" and e["x"] and e["y"] and e["z"])

    def jump_from_circa_spike(self, index, dest, amount):
        row = self.circa_spike(index)
        cx, cz = float(row["x"]), float(row["z"])
        tx, tz = dest
        dx, dz = tx - cx, tz - cz
        length = math.hypot(dx, dz)
        heading = math.atan2(dx, -dz)
        edge = (cx + 1.02 * dx / length, cz + 1.02 * dz / length)
        self.phase = f"ride original CIRCA SPIKE{index}"
        end = self.t + 6
        while self.t < end:
            height = float(self.circa_spike(index)["y"])
            error = math.remainder(heading - self.f("yaw"), math.tau)
            distance = math.hypot(self.f("player_x") - edge[0], self.f("player_z") - edge[1])
            if height >= CIRCA_SPIKE_Y[index] + amount and abs(error) < .22 and distance < .38:
                break
            if self.f("player_y") < height - .25:
                raise ValueError(f"fell off original SPIKE{index}")
            keys = list(next(self.steer(edge, .026, maximum=2.0)))
            if abs(error) > .095:
                keys.append("right" if error > 0 else "left")
            yield keys
        else:
            raise ValueError(f"did not ride original SPIKE{index}")
        self.checkpoint(f"at original SPIKE{index} jump height")
        yield from self.hold(.10, "up")
        yield from self.steer(dest, 1.42, jump=True, maximum=4.55)
        self.checkpoint(f"jumped from original SPIKE{index}")

    def climb_circa(self):
        yield from self.steer((59.77, -6.69), .76)
        yield from self.hold(.10, "up")
        yield from self.steer((59.777, -9.635), 1.23, jump=True, maximum=4.45)
        self.checkpoint("boarded original SPIKE3")
        for start, target in ((3, 2), (2, 1), (1, 0), (0, 5), (5, 4)):
            row = self.circa_spike(target)
            yield from self.jump_from_circa_spike(start, (float(row["x"]), float(row["z"])), 4.30)
        yield from self.jump_from_circa_spike(4, (65.48, -2.65), 11.0)
        self.checkpoint("reached original high CIRCA shelf")
        if self.f("player_y") < 32.0:
            raise ValueError("missed original CIRCA high shelf")

    def cross_circa_shelf(self):
        self.phase = "pass MIKE along the north edge of the original CIRCA shelf"
        for keys in self.steer((50.40, -2.23), 6.10, maximum=4.50):
            if self.f("player_x") < 51.90:
                break
            yield keys
        self.checkpoint("passed the original CIRCA guard")
        if self.f("player_y") < 32.9:
            raise ValueError("fell from the original high CIRCA shelf")
        # Keep moving into the turn: stopping lets MIKE close the gap.
        for keys in self.steer((49.63, 1.04), 1.75, maximum=4.55):
            if self.f("player_x") < 50.04 and self.f("player_z") > -.47:
                break
            yield keys
        self.checkpoint("reached the original raised CIRCA doorway")
        yield from self.steer((48.58, 1.04), 1.35, jump=True)
        self.checkpoint("returned through the original high CIRCA exit", ("SNICK",))
        self.phase = "collect original SNICK fruit on the return"
        yield from self.steer((43.06, -.96), 2.15)
        yield from self.steer((40.73, 2.88), 1.62)
        self.checkpoint("passed both original SNICK bananas")
        yield from self.steer((37.33, 1.04), 1.45)
        yield from self.steer((36.22, 1.04), 1.16)
        if self.room == "SNICK":
            yield from self.steer((36.22, 1.04), 1.25, jump=True)
        self.checkpoint("returned to original VENT from above", ("VENT",))

    def vent_lift_height(self):
        return next(float(e["y"]) for e in self.frame.entities.get("VENTOR", ())
                    if e["x"] and e["y"] and abs(float(e["x"]) - 29.26367) < .03)

    def return_from_upper_vent(self):
        self.checkpoint("at the original VENT east entry", ("VENT",))
        yield from self.hold(.85)
        self.phase = "jump onto the top of the original VENT platform"
        yield from self.steer((32.61, 1.32), 1.55)
        yield from self.aim(-math.pi / 2)
        yield from self.steer((30.82, 1.32), 1.22, jump=True)
        # The original guard can reach the east shore during the turn.
        # Move sideways before another jump so the guard cannot pin Max.
        if self.f("player_x") >= 31.55 or self.f("player_y") <= 30.20:
            for z in (.10, -1.2, 1.10):
                yield from self.steer((32.63, z), .50, maximum=5.05)
                yield from self.steer((30.80, z), 1.24, jump=True, maximum=5.60)
                if self.f("player_x") < 31.55 and self.f("player_y") > 30.20:
                    break
            else:
                raise ValueError("did not land atop the original VENT platform")
            yield from self.steer((30.82, 1.32), .78)
        self.checkpoint("jumped onto the original VENT platform")
        self.phase = "touch the original VENT platform button"
        yield from self.steer((29.16, 5.83), 1.73)
        yield from self.steer((29.16, 8.24), 1.22)
        yield from self.wait_for(lambda: self.vent_lift_height() > 32.36, 6)
        self.checkpoint("original VENT lift raised")
        yield from self.steer((32.95, 7.60), 1.78)
        yield from self.steer((32.90, 1.33), 2.17)
        self.phase = "swim back under the raised original VENT lift"
        for keys in self.steer((30.12, 1.32), 1.62):
            if self.row["locomotion"] == "2":
                break
            yield keys
        if self.row["locomotion"] == "3":
            # A shallow entry can leave Max bobbing above the low portal.
            # Move clear of the wall and dive while moving toward it.
            yield from self.aim(-math.pi / 2)
            yield from self.steer((28.78, 1.30), 1.05)
            for duration in (.48, .77, .90):
                for keys in self.hold(duration, "ctrl", "up"):
                    if self.row["locomotion"] == "2":
                        break
                    yield keys
                if self.row["locomotion"] == "2":
                    break
                yield from self.hold(.22)
                yield from self.steer((28.70, 1.30), .76)
            if self.row["locomotion"] != "2":
                raise ValueError("did not dive toward the original BELLE opening")
        yield from self.swim_to(26.28, 24.50, 1.29, 11, .55,
                                lambda: self.room == "BELLE")
        self.checkpoint("returned under VENT to original BELLE", ("BELLE",))
        for x, y, z, seconds, finished in (
            (22.02, 24.72, 1.25, 8, lambda: self.f("player_x") < 22.30),
            (17.34, 26.03, 1.25, 8, lambda: self.f("player_x") < 17.61),
            (15.33, 27.23, 1.25, 7, lambda: self.f("player_x") < 15.69),
            (15.33, 35.58, 1.25, 12, lambda: self.room == "DELUXE" and self.f("air") > .99),
        ):
            self.phase = f"swim through original BELLE to {(x, y, z)}"
            yield from self.swim_to(x, y, z, seconds, .50, finished)
        self.checkpoint("surfaced in original DELUXE", ("DELUXE",))
        yield from self.aim(0)
        yield from self.steer_water(12.63, 1.25, 2.15, True)
        self.checkpoint("jumped onto the dry original DELUXE bank")
        yield from self.steer((7.94, 1.25), 1.80)
        yield from self.steer((7.02, 1.25), 1.26, jump=True)
        self.checkpoint("returned to original TSQUARE", ("TSQUARE",))

    def return_east_to_tsquare(self):
        yield from self.return_to_joint()
        yield from self.reach_circa_middle()
        yield from self.climb_circa()
        yield from self.cross_circa_shelf()
        yield from self.return_from_upper_vent()
