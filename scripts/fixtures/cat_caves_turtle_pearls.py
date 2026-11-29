"""Ride the three orbiting shells through all 24 TURTLE pearls."""

import math

from fixtures.cat_caves_key_shelf import CatCavesKeyShelf, ENTITY_NAMES


class CatCavesTurtlePearls(CatCavesKeyShelf):
    pipe_seconds = 45
    pipe_aim_lead = .50
    rings = {
        "second turtle approaching the third": range(27, 35),
        "third turtle approaching the fourth": range(35, 43),
        "fourth turtle approaching the final turtle": range(43, 51),
    }

    def wait_for_turtle(self, phase, *keys):
        if phase in self.rings:
            yield from self.collect_ring(self.rings[phase])
        yield from super().wait_for_turtle(phase, *keys)

    def collect_ring(self, objects):
        x, _, z, _ = self.xyzh()
        decks = [row for row in self.frame.entities[""] if row["home_room"] == "TURTLE"
                 and 26.7 < float(row["y"]) < 26.8]
        shell = min(decks, key=lambda row: math.hypot(float(row["x"]) - x, float(row["z"]) - z))
        shell_id = shell["object"]
        last_jump = -100
        deadline = self.t + 90
        while self.t < deadline:
            pearls = [row for row in self.frame.entities.get("TREASURE", ())
                      if row["home_room"] == "TURTLE" and int(row["object"]) in objects]
            if not pearls:
                return
            if self.f("player_y") < 26:
                raise ValueError("fell from the turtle before completing its ring")
            shell = next(row for row in self.frame.entities[""] if row["object"] == shell_id)
            x, z = float(shell["x"]), float(shell["z"])
            nearest = min(math.hypot(float(row["x"]) - x, float(row["z"]) - z) for row in pearls)
            if nearest < 1.45 and self.t - last_jump > 1:
                last_jump = self.t
            # Steer back toward the moving shell while the jump reaches the suspended pearl.
            yield next(self.air_point(x, z, duration=.03, jump_hold=self.t - last_jump < .32))
        raise ValueError("timed out collecting the turtle ring")


control = CatCavesTurtlePearls().control
