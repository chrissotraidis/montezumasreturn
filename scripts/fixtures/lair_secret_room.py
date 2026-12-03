"""Collect the four SECBOXT treasures and return to the west maze rope."""
import math

from fixtures.lair_maze_pearls import ENTITY_FRAMES, ENTITY_NAMES, LairMazePearls


class LairSecretRoom(LairMazePearls):
    def reach_vertical_maze_rope(self):
        yield from self.wait_for(lambda: self.f("player_x") > -23.95, 5, "x")
        yield from self.hold(.095, "ctrl")
        for _ in range(180):
            if self.row["locomotion"] == "4":
                break
            yield self.steer(-23.704, 153.382)
        yield from self.wait_for(lambda: self.f("player_y") > 48.1, 5.5, "up")
        yield from self.hold(.095, "ctrl")
        yield from self.settle(-23.54, 156.29, 1.4)
        initial = int(self.row["treasure"])
        yield from self.settle(-27.8, 156.29, 1.6)
        yield from self.aim(1.5708)
        yield from self.wait_for(lambda: self.f("player_x") > -26.3, 2.5, "up")
        yield from self.hold(.11, "up", "ctrl")
        yield from self.settle(-23.54, 156.29, 1.4)
        if int(self.row["treasure"]) != initial + 1:
            raise ValueError("missed the east maze gem above the ramp")
        yield from self.settle(-26.25, 157.18, 1.9)
        yield from self.aim(3.14)
        yield from self.settle(-28.24, 158.25, 1.5)
        for _ in range(360):
            if self.f("player_z") > 166.75:
                break
            yield self.steer(-28.24, 166.95)
        yield from self.wait_for(lambda: self.f("player_x") < -28.8 and
                                 self.player_velocity("x") < -.5, 7.2, "up")
        initial = int(self.row["treasure"])
        yield from self.hold(.095, "up", "ctrl")
        yield from self.settle(-30.9, 167.72, 1.65)
        yield from self.settle(-31.04, 177.85, 3.7)
        if int(self.row["treasure"]) != initial + 4:
            raise ValueError("missed treasures beyond the SECBOXT door")
        self.checkpoint("cleared the secret rope room")
        yield from self.settle(-31.04, 167.7, 3.25)
        yield from self.settle(-31.02, 164.95, 1.65)
        yield from self.settle(-30.99, 162.05, 1.7)
        for _ in range(400):
            if self.f("player_z") < 150.43:
                break
            yield self.steer(-31, 150.1)
        for _ in range(400):
            if self.f("player_x") > -30.35 and self.player_velocity("x") > .7:
                break
            yield self.steer(-29.05, 150.25)
        yield from self.hold(.095, "ctrl")
        for _ in range(185):
            if self.row["locomotion"] == "4":
                break
            yield self.steer(-29.046, 150.25)
        else:
            raise ValueError("missed the west vertical rope after SECBOXT")
        # Face the west pocket from the same side of the vertical rope as the lower transfer.
        for _ in range(12):
            error = math.remainder(-.03 - self.f("yaw"), math.tau)
            if abs(error) < .025:
                break
            yield from self.seq((min(.30, max(.034, (abs(error) - .04) / 3.05)),
                                 "left" if error > 0 else "right"), (.16,))


control = LairSecretRoom().control
