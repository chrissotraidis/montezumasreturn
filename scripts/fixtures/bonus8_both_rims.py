"""Collect all twelve outside gems and return to the interior of the far drum."""
from fixtures.bonus8_drum_crossing import control as cross_drums, ENTITY_NAMES
from fixtures.bonus9_perfect import steer


def control(frame):
    row = frame.campaign
    if not row or row["state"] != "3" or int(row["treasure"]) < 9:
        return cross_drums(frame)
    # Every inside pearl earns 500 and every outside gem earns 1,000.
    outer = int(row["score"]) // 500 - int(row["treasure"])
    if outer < 6:
        return steer(row, .0262, -5.2)
    if outer < 12:
        return steer(row, -7.9738, 5.2)
    if float(row["player_y"]) > -.1:
        return steer(row, -5.7738, 0)
    return cross_drums(frame)
