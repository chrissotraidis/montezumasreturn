"""Intercept all moving interior pearls, then sweep both exterior gem rings."""
import math

from fixtures import bonus8_rollers as entrance
from fixtures.bonus9_perfect import steer


ENTITY_NAMES = ("TREASURE",)


class RollerRoute:
    def __init__(self):
        self.previous_target = [None, None]
        self.reached_far = False
        self.leaving_tick = None

    def intercept(self, frame, far, side, hop):
        row = frame.campaign
        x, z = float(row["player_x"]), float(row["player_z"])
        choices = []
        for pearl in frame.entities.get("TREASURE", ()):
            if pearl["active"] != "1" or pearl["enabled"] != "1":
                continue
            px, py, pz = (float(pearl[k]) for k in "xyz")
            if (px < -4) != far or math.hypot(py, pz) > 4:
                continue
            # Predict when this ring will put the pearl within running reach
            # on the lower arc. The drums rotate in opposite directions.
            angle = math.atan2(pz - .0103, py + .009)
            for step in range(80):
                seconds = step * .08
                future = angle + (-.5 if far else .5) * seconds
                dy, dz = 2.9 * math.cos(future), 2.9 * math.sin(future)
                if dy > -.7 or abs(dz) > side + .65:
                    continue
                tz = max(-side, min(side, dz))
                travel = max(0., math.hypot(px - x, tz - z) - .73) / 3.88
                if travel > seconds + .3:
                    continue
                ident = pearl["object"]
                cost = seconds + .17 * travel - (.1 if ident == self.previous_target[far] else 0)
                choices.append((cost, ident, px, tz))
                break
        tx, tz = x, 0
        if choices:
            _, self.previous_target[far], tx, tz = min(choices)
        keys = steer(row, tx, tz)
        if (int(row["tick"]) - entrance.landing_tick) % hop < hop // 2:
            keys.append("ctrl")
        return keys

    def control(self, frame):
        row = frame.campaign
        if not row or row["state"] != "3" or entrance.phase != "inside":
            return entrance.control(frame)
        taken, tick = int(row["treasure"]), int(row["tick"])
        if taken < 18:
            return self.intercept(frame, False, 2.9, 13)
        if taken < 36:
            if not self.reached_far and float(row["player_x"]) > -5.6:
                keys = steer(row, -5.7738, 0)
                if (tick - entrance.landing_tick) % 11 < 5:
                    keys.append("ctrl")
                return keys
            self.reached_far = True
            if taken == 35:
                return self.intercept(frame, True, .6, 9)
            return self.intercept(frame, True, 2.6, 13)
        if taken < 42:
            if self.leaving_tick is None:
                self.leaving_tick = tick
            keys = steer(row, -7.9738, 5.2)
            if taken == 36 and (tick - self.leaving_tick) % 13 < 6:
                keys.append("ctrl")
            return keys
        # Return over the gap and move down the outside of the near drum to
        # meet its final two gems before the 65-second clock expires.
        return steer(row, .0262, -6.6 if taken >= 46 else -4.2)


control = RollerRoute().control
