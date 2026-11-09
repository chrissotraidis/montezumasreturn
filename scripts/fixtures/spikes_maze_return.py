"""Leave the original maze and ride the BEACH platform back to BALL."""

import math


class SpikesRingReturn:
    def leave_maze(self):
        yield from self.steer((51.98, -48.27), 2.2)
        yield from self.steer((51.99, -39.23), 2.92)
        yield from self.steer((57.18, -39.22), 1.77)
        self.checkpoint("at the original MAZER exit")
        yield from self.hold(.10, "ctrl")
        yield from self.steer((57.22, -38.13), .92, jump=True)
        self.checkpoint("returned to original MZEXIT", ("MZEXIT",))
        for x, z, seconds in ((58.70, -37.44, .80), (61.0, -36.98, .98),
                              (62.31, -36.48, .79), (62.27, -36.30, .38)):
            yield from self.steer((x, z), seconds)
        self.phase = "wait for the MZEXIT skull to rise"
        self.checkpoint("lined up the MZEXIT return skull")
        yield from self.wait_skull_high(self.exit_skull_height, 14.20, 14.54)
        yield from self.steer((62.28, -34.44), 1.04)
        self.checkpoint("returned to original MZT", ("MZT",))
        yield from self.steer((62.45, -33.29), .74)
        yield from self.steer((63.66, -33.14), .63)
        yield from self.hold(.10, "ctrl")
        yield from self.steer((66.43, -33.14), 1.13, jump=True)
        self.checkpoint("jumped over the stationary skull on the return")
        for x, z, seconds in ((67.69, -32.68, .72), (67.68, -31.12, .84),
                              (67.67, -29.76, .73), (66.12, -29.30, .78),
                              (64.32, -29.04, .78), (63.56, -28.06, .69),
                              (63.20, -26.91, .64), (62.18, -26.91, .72)):
            yield from self.steer((x, z), seconds)
        self.checkpoint("returned to original MZENTER", ("MZENTER",))
        yield from self.steer((59.74, -26.83), 1.04)
        yield from self.aim(math.pi)
        self.phase = "jump the low skull on the way out of the maze"
        yield from self.wait_for(lambda: self.f("player_z") > float(self.maze_skull(True)["z"]) - 1.80,
                                 4, "up")
        yield from self.hold(.88, "up", "ctrl")
        yield from self.steer((59.73, -19.55), 1.27)
        self.checkpoint("returned past the low maze skull")
        self.phase = "run below the last bouncing skull on the way out"
        yield from self.wait_skull_high(lambda: float(self.maze_skull(False)["y"]), 14.16, 14.47)
        yield from self.wait_for(lambda: self.room == "BEACH" and self.f("player_z") > -15.96, 4, "up")
        self.checkpoint("returned to the BEACH with the brass ring", ("BEACH",))

    def exit_skull_height(self):
        return next(float(e["y"]) for e in self.frame.entities.get("", ())
                    if e["home_room"] == "MZEXIT" and e["x"] and e["y"]
                    and abs(float(e["x"]) - 62.50994) < .02
                    and abs(float(e["z"]) + 35.15914) < .02
                    and 13.70 < float(e["y"]) < 15.75)

    def wait_skull_high(self, read_height, low, high):
        previous = read_height()
        deadline = self.t + 5
        while self.t < deadline:
            y = read_height()
            if low < y < high and y > previous:
                return
            previous = y
            yield ()
        raise ValueError("the original return skull did not rise through its window")

    def maze_to_ball(self):
        yield from self.steer((59.73, -13.17), 1.06)
        yield from self.steer((59.56, -11.77), .78)
        yield from self.steer((57.30, -11.72), 1.0)
        self.phase = "wait for the platform on the north BEACH shelf"
        prior = self.platform_z()
        deadline = self.t + 15
        while self.t < deadline:
            z = self.platform_z()
            if z < -11.57 and z < prior:
                break
            prior = z
            yield ()
        else:
            raise ValueError("missed the north BEACH platform")
        yield from self.steer(lambda: (54.887, self.platform_z()), 1.22, jump=True, maximum=4.1)
        yield from self.steer(lambda: (54.887, self.platform_z()), .35)
        self.checkpoint("boarded BEACH platform from the maze side")
        if not 14.30 < self.f("player_y") < 14.56:
            raise ValueError("missed the platform from the maze side")
        self.phase = "ride back to the BALL corridor with the ring"
        yield from self.wait_for(lambda: self.platform_z() > -4.56, 12)
        yield from self.steer((57.48, -3.75), 1.17, jump=True)
        yield from self.hold(.17)
        self.checkpoint("returned to the BALL shelf with the brass ring")
        yield from self.aim(math.pi / 2)
        yield from self.steer((61.59, -3.72), 1.8)
        self.checkpoint("returned to BALL", ("BALL",))
