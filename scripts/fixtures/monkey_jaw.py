"""Open the original Monkey Madness jaw and defeat Taylor with ordinary keys.

Trace PLAYER,LTOOTH,RTOOTH,UPJAW,TAYLOR,PILLDOOR.
"""

import math

from fixtures.guard_fight import punch_guard


def jaw_teeth_seated(route):
    return all(any(row["active"] == "1" for row in route.frame.entities.get(tooth, ()))
               for tooth in ("LTOOTH", "RTOOTH"))


class MonkeyJawRoute:
    def enter_taylor(self):
        self.checkpoint("at the original APE jaw approach with both teeth", ("APE",))
        yield from self.aim(-math.pi / 2)
        yield from self.drive((-50.42, 5.19), 5.25)
        if not jaw_teeth_seated(self):
            yield from self.drive((-50.42, 5.19), 1.17, jump=True)
        self.checkpoint("seated both teeth in the original jaw")
        if not jaw_teeth_seated(self):
            raise ValueError("both original jaw teeth must enable")
        self.phase = "wait for the original upper jaw to open"
        yield from self.hold(7.50)
        yield from self.drive((-52.95, 5.10), 1.25)
        yield from self.drive((-55.13, 5.10), 1.15, jump=True)
        self.checkpoint("entered original GONE2", ("GONE2",))
        yield from self.drive((-63.90, 5.10), 3.35, maximum=4.50)
        self.phase = "fall into the original Taylor arena"
        yield from self.wait_for(lambda: self.room == "TAYCRIB", 8)
        yield from self.hold(.48)
        self.checkpoint("entered original Taylor arena", ("TAYCRIB",))

    def fight_taylor(self):
        yield from punch_guard(self, "TAYLOR", 125, gap=1.36)

    def defeat_taylor_and_exit(self):
        yield from self.drive((-69.40, 5.02), 2.10)
        self.phase = "fight original Taylor with ordinary punches"
        score = self.f("score")
        yield from self.fight_taylor()
        self.checkpoint("defeated original Taylor")
        self.phase = "wait for Taylor's original finish door"
        yield from self.wait_for(lambda: self.f("score") >= score + 5000, 9)
        yield from self.drive((-79.95, 5.10), 4.20)
        yield from self.drive((-83.85, 5.10), 2.40, jump=True)
        self.phase = "drop through the original Monkey Madness finish"
        yield from self.wait_for(lambda: self.room == "GONER" and self.f("player_y") < -64.75, 12)
        self.checkpoint("dropping into the original Monkey Madness finish", ("GONER",))

    def finish_monkey(self):
        yield from MonkeyJawRoute.enter_taylor(self)
        yield from MonkeyJawRoute.defeat_taylor_and_exit(self)
