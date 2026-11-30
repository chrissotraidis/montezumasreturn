"""Collect GEMBOX's guard gems with the first-person strike controls enabled."""
from fixtures.bonus9_perfect import ENTITY_NAMES, control as collect


def control(frame):
    keys = collect(frame)
    if keys is None or not frame.campaign or float(frame.campaign["pitch"]) >= 0:
        return keys
    # While looking down, raise the view before pressing kick again.
    return [key for key in keys if key != "shift"] + ["pageup"]
