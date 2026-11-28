"""Chase the moving treasures in Bonus 1 with ordinary directional inputs."""
import math

target = None
previous_position = None
stalled = 0
retry_after = {}


def control(frame):
    global target, previous_position, stalled
    row = frame.campaign
    if not row:
        return ()
    if row["state"] != "3" or int(row["treasure"]) == 20:
        return None
    if "treasure_total" in row:
        # Native BOUNCE has twenty anonymous movable gems with this getter.
        items = [r for r in frame.entities.get("", ())
                 if r.get("getter") == "004465b4" and r["active"] == "1"]
    else:
        items = frame.entities.get("TREASURE", ())
    if not items:
        return ()
    positions = {item["object"]: tuple(float(item[k]) for k in "xyz") for item in items}
    x, y, z = (float(row["player_" + k]) for k in "xyz")
    tick = int(row["tick"])
    stalled = stalled + 1 if previous_position and math.dist((x, y, z), previous_position) < .004 else 0
    previous_position = x, y, z
    if stalled > 36:
        retry_after[target] = tick + 300
        target = None
        stalled = 0

    def distance(ident):
        tx, ty, tz = positions[ident]
        return math.hypot(tx-x, tz-z) + 1.7*abs(ty-y) + (25 if retry_after.get(ident, 0) > tick else 0)

    if target not in positions or tick % 24 == 0:
        target = min(positions, key=distance)
    tx, ty, tz = positions[target]
    yaw = float(row["yaw"])
    forward = (tx-x)*math.sin(yaw) - (tz-z)*math.cos(yaw)
    side = (tx-x)*math.cos(yaw) + (tz-z)*math.sin(yaw)
    keys = []
    if abs(forward) > .12:
        keys.append("up" if forward > 0 else "down")
    if abs(side) > .12:
        keys.append("x" if side > 0 else "z")
    if ty-y > .5 or stalled > 10:
        keys.append("ctrl")
    return keys
