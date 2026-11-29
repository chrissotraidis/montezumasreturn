"""Cross the upper lanes, descend the chute and sweep the five lower pearl groups."""
import math

from fixtures.bonus9_perfect import steer


LANES = (7, 8, 9, 10, 11, 5, 4, 3, 2, 1)
LOWER_GROUPS = (range(22, 30), range(13, 21), range(49, 65), range(31, 39), range(40, 48))
crossed = False


def control(frame):
    global crossed
    row = frame.campaign
    if not row:
        return ()
    if row["state"] != "3":
        return None
    items = {int(q["object"]): tuple(float(q[k]) for k in "xyz")
             for q in frame.entities.get("TREASURE", ())}
    if not items:
        return ()
    x, y, z = (float(row["player_"+k]) for k in "xyz")
    lower_room = row["room"] == "BONUS5"
    target = next((i for i in LANES if i in items), None)
    if target is not None:
        tx, _, tz = items[target]
        if target <= 5 and not crossed:
            if x < -19:
                crossed = True
            elif z > 29.2:
                tx, tz = -16.4, 27.5
            else:
                tx, tz = -20, 28.6
    elif y > 0:
        tx, tz = -20, 57.8
    elif not lower_room:
        tx, tz = -19.75, 70
    else:
        # Finish one cluster before crossing to the next platform.
        candidates = list(items)
        for group in LOWER_GROUPS:
            remaining = [i for i in group if i in items]
            if remaining:
                candidates = remaining
                break

        def distance(i):
            gx, gy, gz = items[i]
            return math.hypot(gx-x, gz-z) + .7*abs(gy-y)
        tx, _, tz = items[min(candidates, key=distance)]
    keys = steer(row, tx, tz, speed=12 if lower_room else 9, gain=6)
    if int(row["tick"]) % (22 if lower_room else 28) < 8:
        keys.append("ctrl")
    return keys
