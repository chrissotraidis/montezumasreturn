"""Continue ordinary perfect-route controls into the optional room named by MR64_PACING_ROOM."""
import os

from fixtures.lair_perfect import LairPerfect
from fixtures.rat_perfect import RatPerfect
from fixtures.spikes_perfect import SpikesPerfect


class WestMaze(SpikesPerfect):
    def play(self):
        for x, z, seconds in ((59.7, -27.13, .9), (54.52, -27.13, 2.2),
                              (54.52, -30.65, 1.65), (49.27, -30.65, 2.4),
                              (49.27, -33.85, 1.6), (52.25, -33.65, 1.5),
                              (54.15, -34.88, 1.5)):
            yield from self.steer((x, z), seconds)
        self.checkpoint("crossed the west side of the skull maze", ("MZL3",))


class MazeHook(SpikesPerfect):
    def play(self):
        for x, z, seconds in ((62.1, -33.18, .85), (58.5, -33.1, 1.7),
                              (58.4, -34.7, 1.2), (56.2, -34.9, 1.3)):
            yield from self.steer((x, z), seconds)
        self.checkpoint("crossed MZHOOK from the east", ("MZL3",))


class RatReturn(RatPerfect):
    def play(self):
        for x, z, seconds in ((123.3, -41.2, 2.2), (123.3, -44, 1.5),
                              (120, -44.2, 1.7), (120, -49, 2.3),
                              (120.5, -51.1, 1.4), (122.9, -51.8, 1.5)):
            for tick in range(int(seconds / .016)):
                keys = self.steer(x, z)
                if z == -44 and 12 <= tick < 48:
                    keys.append("ctrl")
                yield keys
        self.checkpoint("reached the return passage", ("RESET",))


class LairPit(LairPerfect):
    def play(self):
        yield from self.settle(47, -15.8, 1.6)
        yield from self.settle(41, -15.8, 3.2)
        yield from self.hold(4)


# sim_feedback --inputs-through counts inputs, while the initial trace row is tick 1.
start_tick, route = {
    "MZLEFT": (37572, WestMaze),
    "MZHOOK": (38203, MazeHook),
    "RESET": (2500, RatReturn),
    "PIT": (32041, LairPit),
}[os.environ["MR64_PACING_ROOM"]]
player = route()


def control(frame):
    if int(frame.campaign["tick"]) < start_tick:
        return ()
    player.frame = frame
    return next(player.plan, None)
