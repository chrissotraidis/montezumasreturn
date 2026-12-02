"""Take the canyon gem, upper cave gem and both entrance staircases before Gog."""
import math

from fixtures.temple_treasure_room import TempleTreasureFinish


def steer(row, player, x, z):
    yaw = float(row["yaw"])
    dx = x - float(row["player_x"]) - .22 * float(player["vx"])
    dz = z - float(row["player_z"]) - .22 * float(player["vz"])
    forward = dx * math.sin(yaw) - dz * math.cos(yaw)
    side = dx * math.cos(yaw) + dz * math.sin(yaw)
    return [key for distance, key in ((forward, "up"), (-forward, "down"), (side, "x"), (-side, "z"))
            if distance > .06]


class EntranceTreasure(TempleTreasureFinish):
    # Descend each staircase from its upper pearl, then circle back up the central ramp.
    stairs = ((-11.0, 102.55), (-10.1, 98.5), (-9.80, 95.73), (-8.27, 95.73), (-6.97, 95.73),
              (-7.0, 122.8), (-17.55, 124.8), (-17.55, 106.4), (-17.55, 103.3),
              (-24.35, 102.55), (-24.80, 95.73), (-25.55, 95.73), (-26.98, 95.73), (-28.38, 95.73),
              (-28.38, 122.8), (-17.55, 124.8), (-17.55, 106.4), (-17.55, 103.3))

    def __init__(self):
        super().__init__()
        self.in_shaft = True
        self.ledge_step = 0
        self.stair_step = 0
        self.stair_distance = math.inf
        self.started = None

    def control(self, frame):
        row = frame.campaign
        if not row:
            return ()
        player = frame.entities["PLAYER"][0]
        room = row["room"]
        treasure = int(row["treasure"])
        now = float(row["stage_seconds"])
        x, y, z = (float(row["player_" + axis]) for axis in "xyz")
        if self.in_shaft:
            if room == "NGCAVE":
                self.in_shaft = False
            elif not treasure:
                return steer(row, player, -13.8829, 212.3095)
            elif room == "CANNY" and y > 65:
                return steer(row, player, -15.84, 222.25)
            else:
                return ()
        if self.phase == "exit ledge" and self.ledge_step < 3:
            # Jump for the gem, then recover the upper landing before crossing the next portal.
            tx, tz = (-16.90, 159.18) if self.ledge_step == 2 else (-16.23, 158.72)
            keys = steer(row, player, tx, tz)
            if self.ledge_step == 0:
                if math.hypot(tx - x, tz - z) < .3:
                    self.ledge_step = 1
                    self.started = now
            elif self.ledge_step == 1:
                if treasure >= 2:
                    self.ledge_step = 2
                    self.started = now
                elif now - self.started > 3:
                    raise ValueError("missed the upper cave gem")
                elif (now - self.started) % 1 < .28:
                    keys.append("ctrl")
            elif now - self.started > 2:
                self.ledge_step = 3
                self.started = None
            return keys
        if room == "ENTER" and self.phase == "both entrance buttons":
            if self.stair_step < len(self.stairs):
                tx, tz = self.stairs[self.stair_step]
                distance = math.hypot(tx - x, tz - z)
                if distance < self.stair_distance - .5:
                    self.stair_distance = distance
                    self.started = now
                if distance < .18:
                    self.stair_step += 1
                    self.stair_distance = math.inf
                    self.started = now
                elif now - self.started > 8:
                    raise ValueError(f"missed entrance staircase waypoint {self.stair_step}")
                return steer(row, player, tx, tz)
            if treasure != 8:
                raise ValueError("missing entrance treasure")
        return super().control(frame)

    def seq(self, *steps):
        if self.room != "FLEX" or not any("shift" in step for step in steps):
            yield from super().seq(*steps)
            return
        # The detour changes the two birds' positions at the first attack.
        end = self.t + 45
        next_punch = release = 0
        while self.f("score") < self.flex_entry_score + 1000:
            if self.t > end:
                raise ValueError("eagles survived the hall encounter")
            x, _, z, yaw = self.xyzh()
            birds = [bird for name in ("EAGLEX1", "EAGLEX2") for bird in self.frame.entities.get(name, ())
                     if float(bird["health"]) > 0]
            if not birds:
                yield ()
                continue
            bird = min(birds, key=lambda b: math.hypot(float(b["x"]) - x, float(b["z"]) - z))
            dx, dz = float(bird["x"]) - x, float(bird["z"]) - z
            distance = math.hypot(dx, dz)
            angle = math.remainder(math.atan2(dx, -dz) - yaw, math.tau)
            keys = []
            if abs(angle) > .10:
                keys.append("right" if angle > 0 else "left")
            if abs(angle) < .5 and distance > 1.65:
                keys.append("up")
            if abs(angle) < .40 and distance < 2 and self.t >= next_punch:
                next_punch, release = self.t + .40, self.t + .10
            if self.t < release:
                keys.append("shift")
            yield keys
        yield from self.aim(-1.57)


control = EntranceTreasure().control
