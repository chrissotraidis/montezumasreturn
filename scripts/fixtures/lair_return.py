"""Carry the original bridge fuse through the east return route to DONKSPIT."""

import csv
import json
import math

from fixtures.lair import Lair


class LairReturn(Lair):
    def play(self):
        yield from super().play()
        yield from self.cross_rope()
        yield from self.cross_tiles()
        yield from self.ride_spiral_platform()

    def cross_rope(self):
        for x, z, seconds, tolerance in ((-42.0, 51.28, 9, .26), (-15.7, 51.57, 9, .20),
                                         (-12.45, 51.58, 3, .24)):
            yield from self.go(x, z, seconds, tolerance)
        self.checkpoint("horizontal rope ledge", ("ROPPILT",))
        yield from self.wait_for(lambda: self.f("player_x") >= -12.25, 1, "up")
        yield from self.hold(.66, "up", "ctrl")
        if self.row["locomotion"] != "5":
            raise ValueError("the original horizontal rope did not catch the player")
        yield from self.traverse_pillar_rope()
        yield from self.go(-7.6, 33.3, 2, .20, jump=True)
        yield from self.go(-3.8, 33.13, 2, .24)
        self.checkpoint("crossed the rope into TICTACT", ("TICTACT",))

    def traverse_pillar_rope(self):
        yield from self.hold(.7, "z")
        self.phase = "horizontal rope north"
        yield from self.wait_for(lambda: self.f("player_z") < 33.3, 16, "z")

    def exact(self, x, z, seconds):
        # The route keeps the player facing east for the platform sections.
        end = self.t + seconds
        while self.t < end:
            px, _, pz, _ = self.xyzh()
            player = self.frame.entities["PLAYER"][0]
            dx = max(-3.7, min(3.7, (x - px) * 6)) - float(player["vx"])
            dz = max(-3.7, min(3.7, (z - pz) * 6)) - float(player["vz"])
            keys = []
            if abs(dx) > .29:
                keys.append("up" if dx > 0 else "down")
            if abs(dz) > .29:
                keys.append("x" if dz > 0 else "z")
            yield keys

    def blade_position(self, axis, line):
        height = -.874 if axis == 0 else -.824
        matches = []
        for row in self.frame.entities.get("", ()):
            if row["home_room"] != "TICTACT" or not row["x"]:
                continue
            p = tuple(float(row[k]) for k in ("x", "y", "z"))
            if abs(p[1] - height) < .015 and abs(p[axis] - line) < .09:
                matches.append(p[2 - axis])
        if len(matches) != 1:
            raise ValueError("expected one TICTACT blade; include it in MONTE_ENTITY_ANONYMOUS_ROOM")
        return matches[0]

    def safe_blade_window(self, axis, line, other):
        centre = 27.13 if axis == 0 else 5.47
        p = self.blade_position(axis, line)
        prev_t = self.t
        end = self.t + 6
        while self.t < end:
            yield ()
            q = self.blade_position(axis, line)
            dt = self.t - prev_t
            if dt > 0:
                # The retail blade paths use a sine with angular velocity 2.
                # Forecast the blade while Max crosses its line, including run-up.
                v = (q - p) / dt
                future = (centre + (q - centre) * math.cos(2*s) + (v/2) * math.sin(2*s)
                          for s in (.55, .67, .79, .91, 1.03, 1.15))
                if all(abs(position - other) > 2.05 for position in future):
                    return
            p, prev_t = q, self.t
        raise ValueError("no clear interval to cross the original blade")

    def cross_tiles(self):
        tiles = ((-.51, 33.12), (-.51, 27.12), (5.48, 27.12), (5.48, 33.12),
                 (11.48, 33.12), (11.48, 27.12), (11.48, 21.12), (5.48, 21.12), (-.51, 21.12))
        yield from self.exact(*tiles[0], 1.4)
        for i, ((ax, az), (bx, bz)) in enumerate(zip(tiles, tiles[1:])):
            if i == 3:
                # Land away from the guard on the far side of the fifth tile.
                yield from self.exact(ax, 34.16, .8)
            axis = 0 if ax != bx else 2
            a, b = (ax, bx) if axis == 0 else (az, bz)
            other = (34.16 if i == 3 else az) if axis == 0 else ax
            line = (a + b) / 2
            direction = 1 if a < b else -1
            key = (("down", "up") if axis == 0 else ("z", "x"))[direction == 1]
            field = "player_x" if axis == 0 else "player_z"
            self.phase = f"TICTACT gap {i + 1}"
            yield from self.safe_blade_window(axis, line, other)
            launch = line - direction * 1.18
            goal = b - direction * .85
            floor = -6.015 + i * .99
            yield from self.wait_for(lambda: direction * (self.f(field) - launch) >= 0, 2, key)
            yield from self.wait_for(lambda: direction * (self.f(field) - goal) >= 0 or
                                    self.f("player_y") < floor - 1, 2, key, "ctrl")
            yield from self.exact(bx, 34.16 if i == 3 else bz, .64)
            self.checkpoint(f"landed TICTACT tile {i + 2}", ("TICTACT",))
            if self.f("player_y") < floor + .99 - .55:
                raise ValueError("missed the original tile landing")
            if i in (3, 7):
                if i == 3:
                    yield from self.fight_guard("TIC2", 9.64, 13.30, 31.28, 34.92)
                else:
                    yield from self.fight_guard("TIC1", -2.31, 1.28, 19.35, 22.96)
                yield from self.aim(math.pi / 2)
                yield from self.exact(bx, bz, .8)
        yield from self.exact(-.51, 18.5, 1.45)
        self.checkpoint("entered BOHALLT", ("BOHALLT",))

    def fight_guard(self, enemy, xmin, xmax, zmin, zmax):
        end, next_attack = self.t + 22, self.t
        release = attacks = 0
        while self.t < end:
            rows = self.frame.entities.get(enemy, ())
            if not rows or (rows[0]["health"] and float(rows[0]["health"]) <= 0):
                self.checkpoint("defeated " + enemy)
                return
            target = rows[0]
            ex, ey, ez = (float(target[k]) for k in ("x", "y", "z"))
            x, y, z, yaw = self.xyzh()
            if ey < y - 2 and (not xmin < ex < xmax or not zmin < ez < zmax):
                self.checkpoint("knocked guard off tile " + enemy)
                return
            dist = math.hypot(ex - x, ez - z)
            angle = math.remainder(math.atan2(ex - x, z - ez) - yaw, math.tau)
            keys = []
            if abs(angle) > .11:
                keys.append("right" if angle > 0 else "left")
            dx, dz = math.sin(yaw), -math.cos(yaw)
            if (dist > .79 and abs(angle) < .65 and xmin < x + .42*dx < xmax and
                    zmin < z + .42*dz < zmax):
                keys.append("up")
            if (dist < .45 and abs(angle) < .35 and xmin < x - .34*dx < xmax and
                    zmin < z - .34*dz < zmax):
                keys.append("down")
            if abs(angle) < .48 and dist < 1.24 and self.t >= next_attack:
                attacks += 1
                release, next_attack = self.t + .12, self.t + .26
            if self.t < release:
                keys.append("shift" if attacks % 4 else "space")
            yield keys
        raise ValueError(f"guard fight timed out: {enemy}")

    def spiral_platform(self):
        for row in self.frame.entities.get("", ()):
            if row["home_room"] == "SPIRBRIT" and row["x"]:
                x, y, z = (float(row[k]) for k in ("x", "y", "z"))
                if -1 < y < 4.2 and abs((x + .568)**2 + (z + 5.881)**2 - 53.29) < 1:
                    return x, y, z
        raise ValueError("expected the SPIRBRIT platform; include it in MONTE_ENTITY_ANONYMOUS_ROOM")

    def ride_spiral_platform(self):
        yield from self.exact(-.55, 17.5, 1.4)
        yield from self.exact(-.55, 5.75, 4.7)
        self.checkpoint("entered SPIRBRIT", ("SPIRBRIT",))
        yield from self.exact(-.55, 1.43, 1.8)
        self.phase = "waiting for the low north platform"
        yield from self.wait_for(lambda: -2 < self.spiral_platform()[0] < -1.76 and
                                self.spiral_platform()[2] > 1.2, 18)
        yield from self.hold(.73, "down")
        self.phase = "riding the original platform to the west exit"
        yield from self.wait_for(lambda: self.spiral_platform()[0] < -7.65 and
                                -5.51 < self.spiral_platform()[2] < -5.05, 5)
        yield from self.hold(.65, "down", "ctrl")
        yield from self.exact(-11.1, -5.84, .6)
        self.checkpoint("entered DONKSPIT", ("DONKSPIT",))


def verify(output):
    row = json.loads((output / "report.json").read_text())
    if (row["room"] != "DONKSPIT" or row["replay"] != "0" or int(row["lives"]) != 3 or
            int(row["score"]) != 7100 or int(row["treasure"]) != 11):
        raise ValueError("did not complete the original Lair return route through SPIRBRIT")
    with (output / "entities.csv").open(newline="") as source:
        rooms = {row["home_room"] for row in csv.DictReader(source) if not row["id"]}
    if rooms != {"TICTACT", "SPIRBRIT"}:
        raise ValueError("expected anonymous telemetry from exactly TICTACT and SPIRBRIT")


control = LairReturn().control
