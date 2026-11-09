"""Ride the original Halls Rooter decks from the normal opening.

Use halls_opening.py's feedback options plus MONTE_ENTITY_ANONYMOUS_ROOM=ROOTER.
"""

import math

from fixtures.halls_opening import HallsOpening


class HallsRooter(HallsOpening):
    ROOTER_PIVOTS = (-38.952583, -47.452583, -55.952583)
    ROOTER_Z = -202.347870

    def orbit_platforms(self, room, pivot, center_z, rate, predict=0):
        """Identify the two authored decks by their height and orbit radius."""
        angle = -rate * predict
        c, s = math.cos(angle), math.sin(angle)
        result = []
        for row in self.frame.entities.get("", ()):
            if row["active"] != "1" or row["home_room"] != room or not row["y"]:
                continue
            if abs(float(row["y"]) + 1.008846) > .004:
                continue
            x, z = float(row["x"]) - pivot, float(row["z"]) - center_z
            if abs(x) <= 2.28:
                result.append((row["object"], pivot + c * x - s * z, center_z + s * x + c * z))
        if len(result) != 2:
            raise ValueError(f"expected both live {room} decks near {pivot}; trace that anonymous room")
        return result

    def deck_xz(self, obj, xoff=0, zoff=0):
        row = next((row for row in self.frame.entities.get("", ()) if row["object"] == obj), None)
        if row is None:
            raise ValueError("missing the original moving deck in telemetry")
        return float(row["x"]) + xoff, float(row["z"]) + zoff

    def approach_rooter(self):
        for x, z, seconds in ((-27.89, -200.40, 1.07), (-27.89, -202.35, .90),
                              (-30.83, -202.35, 1.23), (-32.48, -202.35, .92)):
            yield from self.steer((x, z), seconds)
        self.checkpoint("reached the original Rooter launch shelf", ("ROOTER",))

    def rooter_deck_offset(self, pivot, x, z):
        # The second bar sweeps toward the north. Stand south of the
        # deck center on this part of its orbit.
        zoff = -.64 if pivot == self.ROOTER_PIVOTS[1] and x > pivot + .45 and z < self.ROOTER_Z - .55 else 0
        return -.60, zoff

    def rooter_exit_jump(self):
        return -59.08, -1.04, 3.8

    def rooter_bridge(self):
        self.phase = "crossing the original Rooter decks"
        z0 = self.ROOTER_Z
        pivots = self.ROOTER_PIVOTS

        def nearer_deck(pivot, horizon):
            return max(self.orbit_platforms("ROOTER", pivot, z0, .35, horizon),
                       key=lambda row: row[1])

        deadline = self.t + 20
        while self.t < deadline:
            obj, tx, tz = nearer_deck(pivots[0], .93)
            if tx > -36.81 and abs(tz - z0) < .60:
                break
            yield from self.steer((-32.47, -202.35), .01)
        else:
            raise ValueError("no first Rooter pickup window")
        target = lambda: self.deck_xz(obj, .48)
        yield from self.steer(target, .21, jump=True)
        for _ in range(9):
            yield from self.steer(target, .18)
        if self.f("player_y") < .20:
            raise ValueError("missed the first original Rooter deck")
        self.checkpoint("boarded the first original Rooter deck")

        for source, destination in zip(pivots, pivots[1:]):
            deadline = self.t + 15
            while self.t < deadline:
                sx, sz = self.deck_xz(obj)
                x, y, z, _ = self.xyzh()
                next_obj, dx, dz = nearer_deck(destination, .88)
                if (sx < source - 2.04 and dx > destination + 2.02 and abs(dz - z) < 1.5
                        and x < sx - .32 and abs(z - sz) < .70 and y > .18):
                    break
                if y < -.32:
                    raise ValueError("fell from an original Rooter deck")
                offset = self.rooter_deck_offset(source, sx, sz)
                yield from self.steer(self.deck_xz(obj, *offset), .01)
            else:
                raise ValueError("missed an original Rooter transfer window")
            obj = next_obj
            target = lambda: self.deck_xz(obj, .50)
            yield from self.steer(target, .23, jump=True)
            for _ in range(7):
                yield from self.steer(target, .17)
            if self.f("player_y") < .18:
                raise ValueError("missed an original Rooter deck transfer")
            self.checkpoint("landed on the next original Rooter deck")

        deadline = self.t + 15
        takeoff, edge, speed = self.rooter_exit_jump()
        while self.t < deadline:
            _, sz = self.deck_xz(obj)
            x, y, z, _ = self.xyzh()
            if x < takeoff and abs(z - sz) < .65 and y > .18:
                break
            if y < -.32:
                raise ValueError("fell from the last original Rooter deck")
            yield from self.steer(self.deck_xz(obj, edge), .01)
        else:
            raise ValueError("missed the original Rooter exit window")
        z = self.f("player_z")
        yield from self.steer((-62.88, z), .23, jump=True, maximum=speed)
        for _ in range(7):
            yield from self.steer((-62.88, z), .18, maximum=speed)
        if self.f("player_x") > -62.5 or self.f("player_y") < .54:
            raise ValueError("missed the original Rooter west shelf")
        self.checkpoint("landed on the original Rooter west shelf")

    def leave_rooter(self):
        yield from self.steer((-63.41, -204.55), 1.37)
        yield from self.steer((-63.41, -206.36), .99)
        self.checkpoint("crossed the original Rooter bridge", ("LLEAV",))

    def play(self):
        yield from super().play()
        yield from self.approach_rooter()
        yield from self.rooter_bridge()
        yield from self.leave_rooter()


control = HallsRooter().control
