"""Collect both pearl rows and the three gems beyond Gog, then take the normal exit."""
import math

from fixtures.temple_live_finish import LiveTemple


class TreasureRoom:
    # Follow both sides of the chamber before crossing the lip into SEEYA.
    waypoints = ((-106.31, -165.45), (-108.80, -161.31), (-108.80, -164.58),
                 (-111.31, -162.44), (-111.31, -168.46), (-108.80, -169.58),
                 (-108.80, -166.88), (-113.3, -165.32), (-122.5, -165.32))

    def __init__(self):
        self.index = 0
        self.started = None
        self.entry_treasure = None
        self.entry_score = None

    def control(self, frame):
        row = frame.campaign
        now = float(row["stage_seconds"])
        if self.started is None:
            if row["room"] != "TREASURE":
                raise ValueError("expected to enter the treasure chamber from PLACE")
            self.started = now
            self.entry_treasure = int(row["treasure"])
            self.entry_score = int(row["score"])
        if row["state"] == "4":
            if (row["room"] != "SEEYA" or int(row["treasure"]) != self.entry_treasure + 15
                    or int(row["score"]) != self.entry_score + 9000):
                raise ValueError("missing treasure chamber pickups or normal exit")
            return None
        x, z, yaw = (float(row[key]) for key in ("player_x", "player_z", "yaw"))
        target_x, target_z = self.waypoints[self.index]
        dx, dz = target_x - x, target_z - z
        if math.hypot(dx, dz) < .22 and self.index < len(self.waypoints) - 1:
            self.index += 1
            self.started = now
        if now - self.started > 18:
            raise ValueError(f"missed treasure chamber waypoint {self.index}")
        player = frame.entities["PLAYER"][0]
        dx -= .15 * float(player["vx"])
        dz -= .15 * float(player["vz"])
        forward = dx * math.sin(yaw) - dz * math.cos(yaw)
        side = dx * math.cos(yaw) + dz * math.sin(yaw)
        return [key for distance, key in ((forward, "up"), (-forward, "down"), (side, "x"), (-side, "z"))
                if distance > .06]


class TempleTreasureFinish(LiveTemple):
    def __init__(self):
        super().__init__()
        self.chamber = TreasureRoom()

    def control(self, frame):
        if self.chamber.started is not None or (frame.campaign and frame.campaign["room"] == "TREASURE"):
            return self.chamber.control(frame)
        return super().control(frame)


control = TempleTreasureFinish().control
