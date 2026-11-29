"""Strike the GEMBOX guards and collect their factory-produced gems."""
import math


def control(frame):
    row = frame.campaign
    if not row or row["level"].lower() != "bonus9":
        return ()
    if row["state"] != "3":
        return None
    guards = [actor for name, rows in frame.entities.items() if name.startswith("BGEORGE")
              for actor in rows if actor["active"] == "1" and actor["health"] and float(actor["health"]) > 0]
    # The retail preload room holds the thirty counters outside the play area.
    gems = [item for item in frame.entities.get("TREASURE", ()) if abs(float(item["x"])) < 30]
    targets = gems or guards
    if not targets:
        return ()
    position = tuple(float(row["player_" + axis]) for axis in "xyz")
    target = min(targets, key=lambda actor: math.dist(position, tuple(float(actor[k]) for k in "xyz")))
    dx, dz = float(target["x"]) - position[0], float(target["z"]) - position[2]
    angle = math.remainder(math.atan2(dx, -dz) - float(row["yaw"]), math.tau)
    distance = math.hypot(dx, dz)
    keys = []
    if abs(angle) > .10:
        keys.append("right" if angle > 0 else "left")
    if abs(angle) < 1 and distance > (.10 if gems else 1.06):
        keys.append("up")
    if abs(angle) < .6 and distance < 1.6 and int(row["tick"]) % 18 < 6:
        keys.append("shift")
    return keys


ENTITY_NAMES = tuple("BGEORGE" + str(index) for index in range(5))
