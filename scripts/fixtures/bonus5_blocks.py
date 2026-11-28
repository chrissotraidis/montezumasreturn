"""Stomp the native Bonus 5 route with ordinary directional controller inputs."""
import csv
import math
import os

from verify_native_feedback import KEYS

SCAN_KEYS = dict(zip(("c8", "d0", "cb", "cd", "1d", "2a", "39", "2c", "2d", "c9", "d1"), KEYS))
with open(os.environ["MR64_BONUS5_REFERENCE"], newline="") as stream:
    route = [row for row in csv.DictReader(stream) if row["level"].lower() == "bonus5"]
if not route or int(route[-1]["treasure"]) != 29:
    raise ValueError("Expected a complete native Bonus 5 stomp recording")

remainder = [0., 0.]


def control(frame):
    player = frame.campaign
    if not player or player["state"] == "6":
        return None
    index = int(player["tick"]) - 1
    if index >= len(route):
        return ()
    step = route[index]
    keys = {SCAN_KEYS[scan] for scan in step["active_scans"].split(":") if scan in SCAN_KEYS}
    if index == 0:
        return keys

    # Retain native turns and timing. Use small forward/strafe corrections to
    # stay on the narrow blocks as the two engines' landings drift apart.
    previous = route[index - 1]
    correction = []
    for axis in "xz":
        position = "player_" + axis
        velocity = (float(step[position]) - float(previous[position])) / float(step["sim_dt"])
        error = float(previous[position]) - float(player[position])
        correction.append(error + .05 * (velocity - float(player["v" + axis])))
    dx, dz = correction
    yaw = float(player["yaw"])
    for axis, (plus, minus, offset) in enumerate((
        ("up", "down", dx * math.sin(yaw) - dz * math.cos(yaw)),
        ("x", "z", dx * math.cos(yaw) + dz * math.sin(yaw)),
    )):
        native = int(plus in keys) - int(minus in keys)
        remainder[axis] += max(-1., min(1., native + 2 * offset))
        keys.discard(plus)
        keys.discard(minus)
        if abs(remainder[axis]) >= .5:
            direction = 1 if remainder[axis] > 0 else -1
            keys.add(plus if direction == 1 else minus)
            remainder[axis] -= direction
    return keys
