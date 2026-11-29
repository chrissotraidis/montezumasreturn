"""Collect GEMBOX's five guard rewards using the central launch pad."""
import math

from fixtures.bonus9_gems import ENTITY_NAMES, control as chase


def steer(row, target_x, target_z, *, speed=3.9, gain=5):
    x, z, yaw, vx, vz = (float(row[key]) for key in ("player_x", "player_z", "yaw", "vx", "vz"))
    dx = max(-speed, min(speed, gain * (target_x - x))) - vx
    dz = max(-speed, min(speed, gain * (target_z - z))) - vz
    forward = dx * math.sin(yaw) - dz * math.cos(yaw)
    strafe = dx * math.cos(yaw) + dz * math.sin(yaw)
    keys = []
    if abs(forward) > .2:
        keys.append("up" if forward > 0 else "down")
    if abs(strafe) > .2:
        keys.append("x" if strafe > 0 else "z")
    return keys


def control(frame):
    row = frame.campaign
    if not row or row["state"] != "3" or int(row["treasure"]) < 12:
        return chase(frame)
    x, y, z = (float(row["player_" + axis]) for axis in "xyz")
    guards = [guard for name in ENTITY_NAMES for guard in frame.entities.get(name, ())
              if guard["active"] == "1" and float(guard["health"]) > 0]
    gems = [item for item in frame.entities.get("TREASURE", ()) if abs(float(item["x"])) < 30]
    if not guards or (y < 2 and any(float(item["y"]) < 2 for item in gems)):
        return chase(frame)
    target = min(guards, key=lambda guard: math.hypot(float(guard["x"]) - x, float(guard["z"]) - z))
    gx, gz = float(target["x"]), float(target["z"])
    keys = steer(row, gx, gz) if y > 10 else steer(row, -1.3705, 2.1537)
    angle = math.remainder(math.atan2(gx - x, z - gz) - float(row["yaw"]), math.tau)
    if abs(angle) > .12:
        keys.append("right" if angle > 0 else "left")
    if int(row["tick"]) % 16 < 5:
        keys.append("shift")
    return keys
