"""Cross the four original flippers in the normal Halls east cube branch.

Use halls_cross_return.py's feedback options, include FLIP in
MONTE_ENTITY_ANONYMOUS_ROOM, and set MONTE_ENTITY_MATRIX=1.
"""

import math

from fixtures.halls_cross_return import HallsCrossReturn


class HallsFlippers(HallsCrossReturn):
    FLIP_X = 63.829483
    FLIP_Y = 18.393093
    FLIP_Z = -182.001724

    def flipper_phase(self, number, horizon=0):
        pivot_y = self.FLIP_Y + 2 * number
        for row in self.frame.entities.get("", ()):
            if (row["home_room"] == "FLIP" and row.get("m21") and
                    abs(float(row["x"]) - self.FLIP_X) < .01 and
                    abs(float(row["y"]) - pivot_y) < .01):
                angle = math.atan2(float(row["m21"]), float(row["m22"]))
                # Both faces of the original paddle support the player.
                return math.remainder(angle + horizon, math.pi)
        raise ValueError("trace the FLIP path matrices with MONTE_ENTITY_MATRIX=1")

    def cross_flippers(self):
        self.phase = "crossing the original rotating flippers"
        x = 63.83
        for tx, z, seconds in ((63.86, -192.46, 1.45), (63.86, -189.65, 1.24),
                               (x, -184.14, 2.03)):
            yield from self.steer((tx, z), seconds)
        self.checkpoint("at the original Flipper launch ledge", ("FLIP",))
        deadline = self.t + 5
        while self.t < deadline and abs(self.flipper_phase(0, .38)) > .08:
            yield from self.steer((x, -184.14), .01)
        if self.t >= deadline:
            raise ValueError("missed the first original flipper phase")
        # Start back from the ledge so the jump clears the first tilted
        # paddle's near edge. Keep moving toward the far side of the deck.
        yield from self.steer((x, -181.20), .22, jump=True)
        for _ in range(3):
            yield from self.steer((x, -181.20), .17)

        for number in range(4):
            pivot_y = self.FLIP_Y + 2 * number
            pivot_z = self.FLIP_Z + 5 * number
            deadline = self.t + 4
            while self.t < deadline:
                y, z = self.f("player_y"), self.f("player_z")
                phase = self.flipper_phase(number)
                if z > pivot_z + .50 and .47 < phase < 1.08 and y > pivot_y + .65:
                    break
                if y < pivot_y - .75:
                    raise ValueError(f"fell from original flipper {number + 1}")
                yield from self.steer((x, pivot_z + .88), .01)
            else:
                raise ValueError(f"missed original flipper {number + 1}'s takeoff phase")
            self.checkpoint(f"jumped from original flipper {number + 1}")
            target_z = pivot_z + 5.80 if number < 3 else -163.03
            yield from self.steer((x, target_z), .28, jump=True)
            for _ in range(3):
                yield from self.steer((x, target_z), .17)

        yield from self.steer((61.01, -162.99), 1.23)
        yield from self.steer((58.15, -162.99), 1.17)
        self.checkpoint("crossed the original Flippers", ("CLOW",))

    def play(self):
        yield from super().play()
        yield from self.cross_flippers()


control = HallsFlippers().control
