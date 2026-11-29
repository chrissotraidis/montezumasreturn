"""Follow all twelve exterior gems across the native BONUS8 rollers."""
import json

from fixtures.bonus8_native_outer import control as near_rim
from fixtures.bonus9_perfect import steer


def control(frame):
    row = frame.campaign
    if not row or row["level"].lower() != "bonus8" or int(row["treasure"]) < 9:
        return near_rim(frame)
    if row["state"] != "3" or int(row["treasure"]) >= 17:
        return None
    player = frame.entities["PLAYER"][0]
    return steer({**row, "vx": player["vx"], "vz": player["vz"]}, -7.9738, 5.2)


def verify(output):
    row = json.loads((output / "report.json").read_text())
    if (row["room"], row["state"], row["treasure"], row["score"], row["lives"]) != ("BA", "3", "17", "14500", "1"):
        raise ValueError("expected five interior pearls and all twelve exterior gems with the original hat")
