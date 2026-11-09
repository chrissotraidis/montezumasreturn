"""Play the normal Halls north branch after collecting the east cube.

Use halls_ring.py's feedback options plus CONNIE, GEERP, GEERP2, UNDIARCH,
UNDENT and CUBPLAT as entity IDs, and add GEER and UNDIE to the anonymous rooms.
"""

import math

from fixtures.halls_geer import HallsGeer


class HallsNorthCube(HallsGeer):
    CONVEYOR_PERIOD = 4 + math.pi

    def conveyors(self):
        rows = sorted((r for r in self.frame.entities.get("CONNIE", ())
                       if r["active"] == "1" and r["x"] and r.get("m11")),
                      key=lambda r: float(r["z"]), reverse=True)
        if len(rows) != 3:
            raise ValueError("trace all three original CONNIE matrices")
        return rows

    @staticmethod
    def conveyor_phase(index, row):
        # The original simple conveyor moves two units per second
        # between points four units apart. It turns in place at either
        # end; m11 gives the phase of that turn.
        south = -237.14264 - index * 6
        north = south - 4
        z, m11 = float(row["z"]), max(-1, min(1, float(row["m11"])))
        turn = math.pi / 2
        if z < north + .003:
            return 2 + math.acos(-m11) / 2
        if z > south - .003:
            return 4 + turn + math.acos(m11) / 2
        if m11 < 0:
            return (south - z) / 2
        return 2 + turn + (z - north) / 2

    def conveyor_z(self, index, row, horizon):
        south = -237.14264 - index * 6
        north = south - 4
        turn = math.pi / 2
        phase = (self.conveyor_phase(index, row) + horizon * self.conveyor_direction) % self.CONVEYOR_PERIOD
        if phase < 2:
            return south - 2 * phase
        if phase < 2 + turn:
            return north
        if phase < 4 + turn:
            return north + 2 * (phase - 2 - turn)
        return south

    def measure_conveyors(self):
        # TOCONR and TOCONL reverse the authored path when entered.
        # Observe its sign, since the deck keeps its basis on reversal.
        phases = [self.conveyor_phase(i, row) for i, row in enumerate(self.conveyors())]
        yield from self.hold(.11)
        changes = [((self.conveyor_phase(i, row) - phase + self.CONVEYOR_PERIOD / 2)
                    % self.CONVEYOR_PERIOD - self.CONVEYOR_PERIOD / 2)
                   for i, (row, phase) in enumerate(zip(self.conveyors(), phases))]
        change = sorted(changes)[1]
        if abs(change) < .03:
            raise ValueError("could not measure the original conveyor direction")
        self.conveyor_direction = 1 if change > 0 else -1

    def board_conveyor(self, index, offset, horizon):
        landing = self.t + horizon

        def target():
            row = self.conveyors()[index]
            z = self.conveyor_z(index, row, max(0, landing - self.t))
            return -5.71, z + offset

        yield from self.steer(target, .25, jump=True, maximum=4.1)
        for _ in range(8):
            yield from self.steer(target, .19, maximum=4.1)
        if self.f("player_y") < -.25:
            raise ValueError(f"missed original conveyor deck {index + 1}")
        self.checkpoint(f"landed on original conveyor deck {index + 1}")

    def conveyor_bridge(self):
        self.phase = "crossing the three original conveyor decks"
        yield from self.steer((-5.71, -234.47), 1.20)
        yield from self.measure_conveyors()
        deadline = self.t + 12
        while self.t < deadline:
            row = self.conveyors()[0]
            if float(row["z"]) > -237.26 and float(row["m11"]) * self.conveyor_direction > .8:
                break
            yield from self.steer((-5.71, -234.47), .01)
        else:
            raise ValueError("missed the first original conveyor pickup")
        yield from self.board_conveyor(0, .20, 1.30)

        for index in range(2):
            deadline = self.t + 18
            while self.t < deadline:
                source, destination = self.conveyors()[index:index + 2]
                z = float(source["z"])
                _, y, pz, _ = self.xyzh()
                projected = self.conveyor_z(index + 1, destination, .91)
                if (z < -240.66 - 6 * index and pz - projected < 3.95
                        and abs(pz - z) < .58 and .23 < y < .75 and abs(float(source["m11"])) > .72):
                    break
                if y < -.30:
                    raise ValueError("fell from an original conveyor deck")
                # Moving decks carry Max, but the steering feedback lags
                # when they are advancing. Bias toward the launch edge
                # before transferring to a deck moving away from us.
                moving_north = float(source["m11"]) * self.conveyor_direction < -.82
                offset = -.48 if moving_north and z < -239.75 - 6 * index else -.12
                yield from self.steer((-5.71, z + offset), .01, maximum=4.1)
            else:
                raise ValueError("missed an original conveyor transfer window")
            yield from self.board_conveyor(index + 1, .09, .91)

        deadline = self.t + 15
        while self.t < deadline:
            row = self.conveyors()[2]
            z = float(row["z"])
            _, y, pz, _ = self.xyzh()
            if pz < -252.80 and .24 < y < .75 and abs(pz - z) < .58 and abs(float(row["m11"])) > .75:
                break
            if y < -.30:
                raise ValueError("fell from the final original conveyor deck")
            yield from self.steer((-5.71, z - .15), .01, maximum=4.1)
        else:
            raise ValueError("missed the original conveyor exit window")
        yield from self.steer((-5.68, -255.98), .26, jump=True, maximum=4.2)
        yield from self.steer((-5.68, -255.98), 1.55, maximum=4.2)
        if self.f("player_y") < .45:
            raise ValueError("missed the original conveyor exit shelf")
        self.checkpoint("crossed the three original conveyor decks", ("CONMAN",))

    def approach_geer(self):
        self.phase = "collecting the original conveyor exit watermelons"
        for x, z, duration in ((-6.91, -258.88, 1.55), (-4.49, -258.88, 1.22),
                               (-5.67, -258.88, .84), (-5.67, -260.46, 1.00),
                               (-5.67, -261.94, .92), (-7.80, -261.94, 1.13)):
            yield from self.steer((x, z), duration)
        self.checkpoint("entered the original Geer approach", ("TOGEER",))

    def north_cube(self):
        return next((r for r in self.frame.entities.get("", ())
                     if r["home_room"] == "UNDIE" and r["active"] == "1" and r["x"]
                     and abs(float(r["x"]) + 12.044634) < .02
                     and abs(float(r["z"]) + 328.739133) < .02
                     and float(r["y"]) > .8), None)

    def earn_north_cube(self):
        yield from self.steer((-12.035, -318.02), 2.45)
        self.checkpoint("entered the original north cube guard room", ("UNDIE",))
        yield from self.steer((-12.035, -320.14), 1.25)
        score = self.f("score")
        yield from self.fight("UNDIARCH", score + 2000, 70)
        self.checkpoint("defeated the original north archer", ("UNDIE",))
        yield from self.steer((-12.04, -327.29), 4.60)
        cube = self.north_cube()
        if not cube or float(cube["y"]) > 1.70:
            raise ValueError("the original north cube pedestal did not lower")
        yield from self.steer((-12.04, -328.74), .26, jump=True)
        yield from self.steer((-12.04, -328.74), 1.15)
        if self.north_cube() or self.f("score") < score + 3000:
            raise ValueError("did not collect the original north cube")
        self.checkpoint("collected the original north cube", ("UNDIE",))

    def play(self):
        yield from super().play()
        yield from self.conveyor_bridge()
        yield from self.approach_geer()
        yield from self.cross_geer()
        yield from self.earn_north_cube()


control = HallsNorthCube().control
