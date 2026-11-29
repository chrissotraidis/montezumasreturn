"""Earn the original cross in the normal Halls with keyboard input.

Use halls_fastlane.py's feedback options, include OUNDIE in
MONTE_ENTITY_ANONYMOUS_ROOM, and trace OUNDIEAR.
"""

from fixtures.cat_caves import CatCaves
from fixtures.halls_fastlane import HallsFastlane


class HallsCross(HallsFastlane):
    fight = CatCaves.fight
    fight_limits = CatCaves.fight_limits
    enemy = CatCaves.enemy

    def cross_visible(self):
        return any(row["home_room"] == "OUNDIE" and row["active"] == "1" and row["x"]
                   and abs(float(row["x"]) + 110.243698) < .015
                   and abs(float(row["y"]) - 4.394339) < .015
                   and abs(float(row["z"]) + 208.085202) < .015
                   for row in self.frame.entities.get("", ()))

    def earn_cross(self):
        self.phase = "fighting the original cross guard"
        if not self.cross_visible():
            raise ValueError("trace the original cross with MONTE_ENTITY_ANONYMOUS_ROOM=OUNDIE")
        score = self.f("score")
        yield from self.fight("OUNDIEAR", score + 2000, 65)
        self.checkpoint("defeated the original cross guard", ("OUNDIE",))
        yield from self.steer((-112.96, -208.22), 2.30)
        yield from self.steer((-115.58, -208.20), 1.36)
        self.checkpoint("boarded the original cross lift")
        deadline = self.t + 4
        while self.f("player_y") <= 5.35 and self.t < deadline:
            yield from self.steer((-114.49, -208.09), .28)
        if self.f("player_y") <= 5.35:
            raise ValueError("missed the original cross lift")
        yield from self.steer((-110.20, -208.085), .32, jump=True, maximum=4.45)
        deadline = self.t + 1.60
        while self.cross_visible() and self.t < deadline:
            yield from self.steer((-110.20, -208.085), .16, maximum=4.45)
        if self.cross_visible() or self.f("score") < score + 3000:
            raise ValueError("did not collect the original cross")
        self.checkpoint("collected the original cross", ("OUNDIE",))

    def play(self):
        yield from super().play()
        yield from self.earn_cross()


control = HallsCross().control
