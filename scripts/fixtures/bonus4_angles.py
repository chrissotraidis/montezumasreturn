"""Climb the angled bumpers, ride the central shaft and collect the roof treasures."""
import math

from fixtures.bonus9_perfect import steer


SHELVES = (range(54, 60), range(49, 54), range(44, 49), range(40, 44))
PADS = ((4.9, -12.5), (-5, 12.5), (4.9, -12.5), (-5, 12.5))
CENTER = (.0976, -.0769)


class Angles:
    def __init__(self):
        self.phase = 0
        self.coasting = False
        self.roof = False
        self.column = None

    def roof_target(self, items, x, y, z):
        cx, cz = CENTER
        if y > 17 and abs(x-cx) < 1.1 and abs(z-cz) < 1.1:
            return 2.5, cz
        if y < 13 or (y < 15.5 and abs(x-cx) < .7 and abs(z-cz) < .7):
            return CENTER
        if any(i < 16 for i in items):
            # Wait on each radius as the two rings spin past.
            return (1.6 if any(i < 8 for i in items) else 3.1), cz
        columns = [i for i in items if 16 <= i < 40]
        if self.column not in columns:
            def distance(i):
                gx, gy, gz = items[i]
                return math.hypot(gx-x, gz-z) + .1*abs(gy-y)
            self.column = min(columns, key=distance)
        gx, _, gz = items[self.column]
        return gx, gz

    def control(self, frame):
        row = frame.campaign
        if not row:
            return ()
        if row["state"] != "3":
            return None
        items = {int(q["object"]): tuple(float(q[k]) for k in "xyz")
                 for q in frame.entities.get("TREASURE", ())}
        if not items:
            return ()
        x, y, z, vy, vz = (float(row[k]) for k in ("player_x", "player_y", "player_z", "vy", "vz"))
        tick = int(row["tick"])
        jump = tick % 28 < 8
        if all(i >= 40 for i in items):
            # Drop from the roof onto the high pearls over the remaining shelf.
            tx, _, tz = items[min(items)]
            jump = jump and y > 10
        elif self.phase == 0 and (int(row["treasure"]) < 5 or vy <= 10):
            tx, tz = -5.17, -9.3
        elif self.phase == 6:
            self.roof |= y > 17
            tx, tz = self.roof_target(items, x, y, z) if self.roof else CENTER
            jump = jump and self.roof and all(i >= 16 for i in items)
        else:
            if self.phase == 0:
                self.phase = 1
            if self.phase == 5:
                if z < -11 and abs(x-.1) < .3 and 0 < y < 2.1:
                    self.phase = 6
            else:
                side = -1 if self.phase % 2 else 1
                if z*side > 10 and vz*side < -10 and not self.coasting:
                    self.phase += 1
                    self.coasting = True
            if self.coasting:
                # Preserve the launch velocity until the central shaft is behind us.
                direction = 1 if self.phase % 2 == 0 else -1
                if z*direction < 7 and vy > -8:
                    return ("ctrl",) if jump else ()
                self.coasting = False
            if self.phase <= 4:
                index = self.phase-1
                tx, tz = PADS[index]
                pearl = next((i for i in SHELVES[index] if i in items), None)
                if pearl is not None:
                    tx, _, tz = items[pearl]
                if self.phase == 1 and y < -25 and z > -11:
                    tx = -5.17
            else:
                tx, tz = (.1, -12.5) if self.phase == 5 else CENTER
            jump = (tick+5) % 28 < 8
        keys = steer(row, tx, tz, speed=9, gain=6)
        if jump:
            keys.append("ctrl")
        return keys


control = Angles().control
