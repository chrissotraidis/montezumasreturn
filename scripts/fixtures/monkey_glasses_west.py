"""Carry the original arrow across the four moving ledges to LOWUPTRI.

Use MONTE_ENTITY_ANONYMOUS_ROOM=PLATRO,HUB,GLASSES and --entity-ids=PLAYER.
"""

import math

from fixtures.monkey_glasses import MonkeyGlasses


class MonkeyGlassesWest(MonkeyGlasses):
    EAST_ORBIT = -17.9119
    EAST_LINEAR = -17.521959
    WEST_LINEAR = -16.712099
    WEST_ORBIT = -17.062039

    def platform(self, height):
        rows = [row for row in self.frame.entities.get("", ())
                if row["home_room"] == "GLASSES" and abs(float(row["y"]) - height) < .025]
        if len(rows) != 1:
            raise ValueError(f"expected one GLASSES ledge at height {height}")
        return float(rows[0]["x"]), float(rows[0]["z"])

    def jump_to_ledge(self, height, duration, dx=0, dz=0):
        end = self.t + duration
        while self.t < end:
            x, z = self.platform(height)
            yield from self.steer_water(x + dx, z + dz, .036, True)

    def ledge_near_player(self, height, distance):
        return math.dist(self.platform(height), (self.f("player_x"), self.f("player_z"))) < distance

    def play(self):
        yield from self.enter_glasses()
        yield from self.collect_arrow()
        yield from self.climb_glasses_ramp(5)
        self.checkpoint("at the ramp beside the east orbiting ledge")
        self.phase = "waiting for the east orbiting ledge"
        yield from self.wait_for(lambda: math.dist(self.platform(self.EAST_ORBIT),
                                                  (16.17, 22.21)) < 3.15, 14)
        yield from self.jump_to_ledge(self.EAST_ORBIT, 1.22)
        if self.f("player_y") < -18.15:
            raise ValueError("missed east orbiting ledge")
        self.checkpoint("landed on the east orbiting ledge")

        for height, label, distance, duration, wait in (
            (self.EAST_LINEAR, "east linear", 3.05, 1.18, 15),
            (self.WEST_LINEAR, "west linear", 2.8, 1.19, 16),
            (self.WEST_ORBIT, "west orbiting", 2.8, 1.19, 16),
        ):
            self.phase = f"waiting for the {label} ledge"
            yield from self.wait_for(lambda: self.ledge_near_player(height, distance), wait)
            yield from self.jump_to_ledge(height, duration)
            if self.f("player_y") < height + .4:
                raise ValueError(f"missed {label} ledge")
            self.checkpoint(f"jumped toward the {label} ledge")

        # The two decks first overlap. Move onto the orbiting deck as they
        # separate so its western approach carries Max to the last jump.
        yield from self.hold(.55)
        yield from self.jump_to_ledge(self.WEST_ORBIT, 1.17, -.52, .19)
        yield from self.hold(.2)
        if abs(self.f("player_y") + 16.316) > .2:
            raise ValueError("Max is not riding the west orbiting ledge")
        self.checkpoint("settled on the west orbiting ledge")
        self.phase = "waiting for the west orbiting ledge near the exit"
        yield from self.wait_for(lambda: math.dist(self.platform(self.WEST_ORBIT),
                                                  (-1.05, 4.09)) < 4.74, 15)
        x, z = self.platform(self.WEST_ORBIT)
        yield from self.steer_water(x - .63, z - .58, .32)
        yield from self.steer_water(-1.01, 4.34, 1.04, True)
        yield from self.steer_water(-1.65, 4.40, .36)
        self.checkpoint("landed on the west GLASSES ramp")
        yield from self.steer_water(-6.62, 4.32, 1.84, True)
        self.checkpoint("entered LOWUPTRI with the arrow", ("LOWUPTRI",))


control = MonkeyGlassesWest().control
