"""Earn the east cube in the normal Halls after the original ski jump.

Use halls_ski.py's feedback options, add KILLER to the anonymous rooms,
and trace KILLAR and KILLMASK.
"""

from fixtures.cat_caves import CatCaves
from fixtures.halls_ski import HallsSki


class HallsEastCube(HallsSki):
    enemy = CatCaves.enemy
    fight = CatCaves.fight

    def east_cube(self):
        return next((row for row in self.frame.entities.get("", ())
                     if row["home_room"] == "KILLER" and row["active"] == "1" and row["x"]
                     and abs(float(row["x"]) + 1.674338) < .012
                     and abs(float(row["z"]) + 190.294756) < .012
                     and float(row["y"]) > 21.95), None)

    def killmask_active(self):
        rows = self.frame.entities.get("KILLMASK", ())
        if not rows:
            raise ValueError("trace the original KILLMASK")
        return any(row["active"] == "1" for row in rows)

    def earn_east_cube(self):
        self.phase = "waking the original east archer"
        yield from self.steer((8.04, -189.94), 1.95)
        yield from self.steer((14.28, -190.28), 2.15)
        if not self.killmask_active() or self.east_cube() is None:
            raise ValueError("did not wake the original east archer or trace its cube")
        self.checkpoint("woke the original east archer", ("KILLER",))
        score = self.f("score")
        yield from self.fight("KILLAR", score + 2000, 65)
        if self.killmask_active():
            raise ValueError("the original archer did not release the room exits")
        self.checkpoint("defeated the original east archer", ("KILLER",))

        deadline = self.t + 6
        while self.f("player_x") > .82 and self.t < deadline:
            yield from self.steer((.17, -190.29), .01)
        cube = self.east_cube()
        if not cube or float(cube["y"]) > 22.2:
            raise ValueError("the original cube pedestal did not lower")
        yield from self.steer((-1.66, -190.29), .26, jump=True)
        yield from self.steer((-1.66, -190.29), 1.04)
        if self.east_cube() is not None or self.f("score") < score + 3000:
            raise ValueError("did not collect the original east cube")
        self.checkpoint("collected the original east cube", ("KILLER",))

    def leave_east_cube(self):
        self.phase = "returning from the original east cube pedestal"
        yield from self.steer((8.02, -190.27), 3.11)
        yield from self.steer((8.02, -193.63), 1.25)
        # The hall beyond the north doorway rises by about 0.4 units.
        yield from self.steer((8.02, -195.02), .27, jump=True)
        yield from self.steer((8.02, -195.02), .90)
        self.checkpoint("jumped through the original east cube exit", ("FALLING",))
        yield from self.descend_east_shaft()
        self.checkpoint("returned east cube to TOUT", ("TOUT",))

    def descend_east_shaft(self):
        yield from self.steer((6.31, -196.63), 1.0)
        yield from self.steer((6.30, -203.09), 2.12)
        yield from self.steer((5.12, -203.09), .91)

    def play(self):
        yield from super().play()
        yield from self.earn_east_cube()


control = HallsEastCube().control
