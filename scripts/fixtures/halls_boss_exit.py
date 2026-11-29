"""Use the earned Montezuma key to open the original final west exit."""

import math

from fixtures.halls_north_return import HallsNorthReturn


class HallsBossExit(HallsNorthReturn):
    def return_boss_key(self):
        suffix = "X" if self.row["level"] == "woodx" else ""
        self.phase = "returning from the original Montezuma arena with its key"
        # The arena floor is lower than the corridor. Jump through the
        # portal lip while aligned with the original narrow doorway.
        yield from self.steer((16.20, -175.47), 4.90)
        yield from self.aim(-math.pi / 2)
        yield from self.steer((13.87, -175.47), .48, jump=True, maximum=4.3)
        yield from self.steer((13.87, -175.47), 1.12, maximum=4.3)
        self.checkpoint("carried the original boss key out of the arena", ("TOBOSS" + suffix,))
        for x, z, seconds in ((10.56, -175.48, 1.43), (10.56, -184.99, 3.46),
                              (6.60, -184.99, 1.70)):
            yield from self.steer((x, z), seconds)
        deadline = self.t + 15
        while self.f("player_x") > .76 and self.t < deadline:
            yield from self.steer((.64, -184.99), .01, maximum=4.7)
        if self.f("player_x") > .76:
            raise ValueError("could not pass the original rotating door in reverse")
        # The hub walkway is about .71 units above the dirt beside it.
        yield from self.steer((-1.82, -184.99), .48, jump=True, maximum=4.3)
        yield from self.steer((-1.82, -184.99), 1.14, maximum=4.3)
        yield from self.steer((-10.41, -184.83), 3.24)
        if not self.object_enabled("ENDGAME") or not self.object_enabled("MBKEYRING"):
            raise ValueError("the original boss key did not open the final west exit")
        self.checkpoint("used the original boss key", ("WSTART" + suffix,))

    def finish_halls(self):
        self.phase = "approaching the original west finish trigger"
        deadline = self.t + 8
        while self.f("player_x") > -16.69 and self.t < deadline:
            yield from self.steer((-20.65, -184.83), .01)
        if self.f("player_x") > -16.69:
            raise ValueError("did not reach the original Halls finish trigger")
        # The original update takes Max over the finish line after the
        # controller releases the keys. Verify state and exit flag in CSV.
        room = "WSTARTX" if self.row["level"] == "woodx" else "WSTART"
        self.checkpoint("approached the original Halls finish trigger", (room,))
