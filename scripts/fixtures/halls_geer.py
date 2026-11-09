"""Board the three original flat decks carried by the Geer machinery."""

import math

from fixtures.halls_ring import HallsRing


class HallsGeer(HallsRing):
    GEER_PIVOTS = (-272.471497, -286.471497, -300.471497)
    GEER_PIVOT_Y = -.825889

    def geer_decks(self, horizon=0):
        now = self.t
        if getattr(self, "gear_sample_time", None) != now:
            angles, phases = [], []
            previous = getattr(self, "gear_angles", None)
            for index, pivot in enumerate(self.GEER_PIVOTS):
                # The flat deck is four units from its pivot. The
                # moving arm, sweep bar and light are separate objects.
                rows = [row for row in self.frame.entities.get("", ())
                        if row["home_room"] == "GEER" and row["active"] == "1"
                        and row["x"] and row.get("m11") and abs(float(row["x"]) + 11.910707) < .02
                        and abs(float(row["m11"]) - 1) < .004 and abs(float(row["m22"]) - 1) < .004
                        and abs(math.hypot(float(row["y"]) - self.GEER_PIVOT_Y,
                                           float(row["z"]) - pivot) - 4) < .025]
                if len(rows) != 1:
                    raise ValueError(f"trace original Geer deck {index + 1}; found {len(rows)}")
                row = rows[0]
                angle = math.atan2(float(row["z"]) - pivot, float(row["y"]) - self.GEER_PIVOT_Y)
                phase = math.asin(max(-1, min(1, angle / 1.57)))
                if previous and (angle < previous[index] or
                                 (angle == previous[index] and math.cos(self.gear_phases[index]) < 0)):
                    phase = math.pi - phase
                angles.append(angle)
                phases.append(phase)
            self.gear_angles, self.gear_phases, self.gear_sample_time = angles, phases, now

        # The authored rocking path has amplitude 1.57 and rate .75.
        result = []
        for pivot, phase in zip(self.GEER_PIVOTS, self.gear_phases):
            angle = 1.57 * math.sin(phase + .75 * horizon)
            result.append((self.GEER_PIVOT_Y + 4 * math.cos(angle), pivot + 4 * math.sin(angle)))
        return result

    def gear_jump(self, index, offset, horizon):
        landing = self.t + horizon

        def target():
            _, z = self.geer_decks(max(0, landing - self.t))[index]
            return -11.91, z + offset

        yield from self.steer(target, .28, jump=True, maximum=4.15)
        for _ in range(7):
            yield from self.steer(target, .19, maximum=4.15)
        y, _ = self.geer_decks()[index]
        if self.f("player_y") < y + .25:
            raise ValueError(f"missed original Geer deck {index + 1}")
        self.checkpoint(f"boarded original Geer deck {index + 1}", ("GEER",))

    def cross_geer(self):
        self.phase = "crossing the three original Geer decks"
        yield from self.steer((-11.40, -261.94), .30, jump=True, maximum=4.2)
        yield from self.steer((-11.40, -261.94), 1.40, maximum=4.2)
        yield from self.steer((-11.91, -263.24), 1.10)
        self.checkpoint("reached the original Geer launch edge", ("GEER",))
        # Two different updates disambiguate which half of the cycle
        # the deck is on before predicting its first landing window.
        self.geer_decks()
        yield from self.steer((-11.91, -263.23), .04)
        deadline = self.t + 13
        while self.t < deadline:
            y, z = self.geer_decks(.93)[0]
            if z > -268.52 and y < -.53:
                break
            yield from self.steer((-11.91, -263.23), .01)
        else:
            raise ValueError("missed the first original Geer window")
        yield from self.gear_jump(0, 1.25, .93)

        for index in range(2):
            deadline = self.t + 14
            while self.t < deadline:
                sy, sz = self.geer_decks()[index]
                dy, dz = self.geer_decks(.76)[index + 1]
                _, y, z, _ = self.xyzh()
                # At the low end of the swing the source's vertical
                # velocity is small enough to jump across the gap.
                if (sz < self.GEER_PIVOTS[index] - 3.85 and sy < -.71 and z < sz - 1.34
                        and abs(y - sy - .65) < .42 and z - (dz + 1.55) < 3.15 and dy + .65 < y + .68):
                    break
                if y < sy - 1.1:
                    raise ValueError(f"fell from original Geer deck {index + 1}")
                yield from self.steer((-11.91, sz - 1.82), .01, maximum=4.1)
            else:
                raise ValueError("missed an original Geer transfer window")
            yield from self.gear_jump(index + 1, 1.52, .76)

        deadline = self.t + 14
        while self.t < deadline:
            sy, sz = self.geer_decks()[2]
            _, y, z, _ = self.xyzh()
            if z < -305.93 and y > .55 and self.geer_decks(.14)[2][0] > sy and abs(y - sy - .65) < .42:
                break
            if y < sy - 1.1:
                raise ValueError("fell from the final original Geer deck")
            yield from self.steer((-12.52, sz - 1.70), .01, maximum=4.15)
        else:
            raise ValueError("missed the original Geer exit window")

        # Use the solid shelf on the west side of the shaft. Boarding
        # its elevator from above causes it to descend for the return.
        yield from self.steer((-13.32, -309.92), .29, jump=True, maximum=4.25)
        yield from self.steer((-13.32, -309.92), 1.30, maximum=4.25)
        if self.f("player_y") < .32:
            raise ValueError("missed the original Geer exit shelf")
        self.checkpoint("reached the original Geer exit shelf", ("GEER",))
        yield from self.steer((-13.31, -311.48), .86)
        yield from self.steer((-12.02, -311.50), .86)
        yield from self.steer((-12.02, -313.36), 1.20)
        self.checkpoint("left the original Geer room", ("TOUND",))
