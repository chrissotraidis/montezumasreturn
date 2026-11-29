"""Collect both rotating spirals, the lift column and the final drop in WHIRL."""
import math

from fixtures import bonus_collect


class Whirl:
    def __init__(self):
        self.previous = {}

    def control(self, frame):
        row = frame.campaign
        if not row or row["state"] != "3":
            return None
        items = {int(item["object"]): tuple(float(item[k]) for k in "xyz")
                 for item in frame.entities.get("TREASURE", ())}
        if not items:
            return ()
        # The four floor rows can be swept with the ordinary nearest-gem chase.
        if any(index < 24 for index in items):
            return bonus_collect.control(frame)

        x, y, z = (float(row["player_" + axis]) for axis in "xyz")
        lower = [index for index in items if 25 <= index <= 44]
        upper = [index for index in items if 51 <= index <= 76]
        jump = False
        if lower:
            # Intercept the outside of the lower spiral and work inward. Its
            # center is also an updraft, so crossing it early loses floor time.
            index = max(lower)
            tx, _, tz = items[index]
            px, pz = self.previous.get(index, (tx, tz))
            self.previous.update({i: (p[0], p[2]) for i, p in items.items()})
            cx, cz = -6.1, -21.8
            angle = math.atan2(tz-cz, tx-cx)
            previous_angle = math.atan2(pz-cz, px-cx)
            change = (angle-previous_angle+math.pi) % math.tau - math.pi
            radius = math.hypot(tx-cx, tz-cz)
            travel = min(.8, math.hypot(x-tx, z-tz)/11.)
            angle += change*travel/.016
            tx, tz = cx+radius*math.cos(angle), cz+radius*math.sin(angle)
        elif upper:
            # Stay centered on the narrow elevated bridge. Each upper gem
            # crosses it once per revolution on this side of the hub.
            tx = -6.1
            if y < 9.9 or (z < -19.2 and y < 11.8):
                tz = -21.8
            else:
                gx, _, gz = items[max(upper)]
                tz = -7.4-math.hypot(gx-tx, gz+7.4)
        elif any(index >= 77 for index in items):
            tx, tz = -6.1, 3.9
            jump = 77 in items and z > 1.4 and y > 10.
        else:
            return bonus_collect.control(frame)

        dx, dz = tx-x-.2*float(row["vx"]), tz-z-.2*float(row["vz"])
        yaw = float(row["yaw"])
        forward = dx*math.sin(yaw)-dz*math.cos(yaw)
        strafe = dx*math.cos(yaw)+dz*math.sin(yaw)
        keys = [key for amount, key in ((forward, "up"), (-forward, "down"),
                                        (strafe, "x"), (-strafe, "z")) if amount > .08]
        if jump:
            keys.append("ctrl")
        return keys


control = Whirl().control
