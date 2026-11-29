"""Drop through the pearl column, climb the spiral and return through the top pearl."""
import math

from fixtures.bonus9_perfect import steer

climbing = False
final_launch = False
center = None


def control(frame):
    global center, climbing, final_launch
    row = frame.campaign
    if not row:
        return ()
    if row["state"] != "3":
        return None
    items = {int(item["object"]): item for item in frame.entities.get("TREASURE", ())}
    if center is None:
        center = float(items[0]["x"]), float(items[0]["z"])
    tick, y, vy = int(row["tick"]), float(row["player_y"]), float(row["vy"])
    center_x, center_z = center
    if y < 1:
        climbing = True
    if not climbing:
        keys = steer(row, center_x, center_z, speed=9, gain=6)
        if 48 <= tick < 58:
            keys.append("ctrl")
        return keys

    next_gem = next((i for i in range(20, 32) if i in items), None)
    index = 0 if next_gem is None else next_gem - 20
    if vy <= 0 and y < 4.3585 + 4 * index - 2.8:
        # Recover on the nearest reachable lower paddle after a missed flight.
        index = max(0, min(index, math.floor((y + 1.65) / 4)))
    if next_gem is None:
        final_launch |= vy > 7
        index = 11
    # The twelve paddles are four units apart vertically, with their
    # approach points rotated about the central shaft by .785 per floor.
    angle = .785 * index
    x = center_x + 8 * math.cos(angle) + 5 * math.sin(angle)
    z = center_z - 8 * math.sin(angle) + 5 * math.cos(angle)
    if final_launch:
        x, z = center_x, center_z
    keys = steer(row, x, z, speed=9, gain=6)
    if tick % 28 < 9:
        keys.append("ctrl")
    return keys
