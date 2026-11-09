"""Ride the six original Wheels decks in the normal Halls east branch.

Use halls_crepe.py's feedback options and also trace anonymous WHEELS models.
"""

import math

from fixtures.halls_crepe import HallsCrepe


class HallsWheels(HallsCrepe):
    WHEEL_X = 26.180647

    def wheel_deck(self, number, horizon=0):
        pivot_y = 34.684425 + 2 * number
        pivot_z = -144.178070 + 4.5 * number
        for row in self.frame.entities.get("", ()):
            if row["home_room"] != "WHEELS" or not row["y"] or abs(float(row["x"]) - self.WHEEL_X) > .03:
                continue
            y = float(row["y"]) - pivot_y
            z = float(row["z"]) - pivot_z
            if abs(math.hypot(y, z) - 1.5) < .012:
                angle = 2 * horizon
                c, s = math.cos(angle), math.sin(angle)
                return pivot_y + c * y - s * z, pivot_z + s * y + c * z
        raise ValueError("trace the original WHEELS decks with MONTE_ENTITY_ANONYMOUS_ROOM")

    def board_first_wheel(self):
        x = 26.12
        yield from self.steer((x, -148.82), .76)
        deadline = self.t + 5
        while self.t < deadline:
            y, z = self.wheel_deck(0, .90)
            if y < 35.0 and z < -145.52:
                break
            yield from self.steer((x, -148.82), .01)
        else:
            raise ValueError("missed the first original wheel phase")

        landing = self.t + .90

        def target():
            return x, self.wheel_deck(0, max(0, landing - self.t))[1] - .50

        yield from self.steer(target, .22, jump=True)
        for _ in range(7):
            yield from self.steer(target, .18)
        self.checkpoint("boarded the first original wheel deck", ("WHEELS",))

    def wheel_transfers(self):
        x = 26.12
        for source in range(5):
            deadline = self.t + 9
            while self.t < deadline:
                sy, sz = self.wheel_deck(source)
                py, pz = self.f("player_y"), self.f("player_z")
                vy = float(self.frame.entities["PLAYER"][0]["vy"])
                travel = None
                if .42 < py - sy < .87 and pz > sz + .36:
                    # A rising deck contributes to the jump. Find a
                    # reachable leading edge as Max descends.
                    launch_vy = max(3.7, 4.0 + vy)
                    for horizon in (.70, .78, .86, .94, 1.02, 1.10, 1.18, 1.26):
                        y, z = self.wheel_deck(source + 1, horizon)
                        reach = py + launch_vy * horizon - 4.7 * horizon**2 - y - .60
                        if (reach > .03 and z - .72 - pz < 3.45 * horizon + .18
                                and launch_vy - 9.4 * horizon < 1.2):
                            travel = horizon
                            break
                if travel is not None:
                    break
                if py < sy - 1.1:
                    raise ValueError(f"fell from original wheel {source + 1}")
                yield from self.steer((x, sz + .76), .01)
            else:
                raise ValueError(f"missed the window to original wheel {source + 2}")

            landing = self.t + travel

            def target():
                return x, self.wheel_deck(source + 1, max(0, landing - self.t))[1] - .55

            yield from self.steer(target, .25, jump=True)
            for _ in range(8):
                yield from self.steer(target, .15)
            if self.f("player_y") < self.wheel_deck(source + 1)[0] + .20:
                raise ValueError(f"missed original wheel {source + 2}")
            self.checkpoint(f"landed on original wheel {source + 2}")

    def leave_wheels(self):
        deadline = self.t + 7
        while self.t < deadline:
            sy, sz = self.wheel_deck(5)
            py, pz = self.f("player_y"), self.f("player_z")
            if pz > max(sz + .40, -122.20) and py > 45.55 and .40 < py - sy < .87:
                break
            if py < sy - 1.1:
                raise ValueError("fell from the final original wheel")
            yield from self.steer((26.12, sz + .76), .01)
        else:
            raise ValueError("missed the final original wheel exit phase")
        yield from self.steer((26.12, -117.54), .26, jump=True)
        yield from self.steer((26.12, -117.54), 1.27)
        if self.f("player_z") < -118.4 or self.f("player_y") < 45.9:
            raise ValueError("missed the final original wheel shelf")
        yield from self.steer((24.87, -117.54), .95)
        self.checkpoint("crossed the six original Wheels decks", ("ROUND",))

    def play(self):
        yield from super().play()
        yield from self.board_first_wheel()
        yield from self.wheel_transfers()
        yield from self.leave_wheels()


control = HallsWheels().control
