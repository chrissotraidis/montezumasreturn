"""Ride the outside of the far roller to catch its rotating gems."""
from fixtures.bonus8_drum_crossing import control as cross_drums, ENTITY_NAMES
from fixtures.bonus9_perfect import steer


def control(frame):
    row = frame.campaign
    if not row or int(row["treasure"]) < 28:
        return cross_drums(frame)
    if row["state"] != "3":
        return None
    return steer(row, -7.9738, 5.2)
