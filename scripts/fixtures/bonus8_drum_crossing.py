"""Cross both rollers and intercept pearls as they rotate through the lower lanes."""
import math

from fixtures import bonus8_rollers as entrance
from fixtures.bonus9_perfect import steer


ENTITY_NAMES = ("TREASURE",)
previous_angles = {}


def control(frame):
    row = frame.campaign
    if entrance.phase != "inside" or not row or row["state"] != "3":
        return entrance.control(frame)
    x = float(row["player_x"])
    taken = int(row["treasure"])
    tick = int(row["tick"]) - entrance.landing_tick
    pearls = frame.entities.get("TREASURE", ())
    # Finish the far drum before attempting the return across the gap.
    hold_far_drum = taken >= 23 and any(
        float(item["x"]) < -4 and math.hypot(float(item["y"]), float(item["z"])) < 4
        and item["active"] == "1" and item["enabled"] == "1" for item in pearls)
    choices = []
    for pearl in pearls:
        px, py, pz = (float(pearl[axis]) for axis in "xyz")
        ident = int(pearl["object"])
        angle = math.atan2(pz - .0103, py + .009)
        previous = previous_angles.get(ident, angle)
        previous_angles[ident] = angle
        if (pearl["enabled"] != "1" or pearl["active"] != "1" or abs(px - x) > 12
                or math.hypot(py, pz) > 4 or (taken < 10 and px < -4) or (hold_far_drum and px > -4)):
            continue
        velocity = math.remainder(angle - previous, math.tau) / .016
        if abs(velocity) < .01:
            continue
        crossing = ((math.pi - angle) * math.copysign(1, velocity)) % math.tau / abs(velocity)
        travel = max(0., abs(px - x) - .76) / 3.85
        if travel > crossing + .6:
            crossing += math.tau / abs(velocity)
        choices.append((crossing + .04 * travel, px))
    keys = steer(row, min(choices)[1] if choices else x, .6 if hold_far_drum else 0)
    # Take shorter hops in the first drum. Change cadence on the far drum
    # to stay above its rotating slats while crossing between the pearl lanes.
    period = 13
    if taken >= 19:
        tick += 6
        period = 19 if taken < 22 else 17
    if tick % period < period // 2:
        keys.append("ctrl")
    return keys
