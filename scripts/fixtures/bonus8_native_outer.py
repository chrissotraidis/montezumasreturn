"""Collect the first drum's six exterior gems in the original Mac engine."""
from fixtures.bonus8_native import control as approach
from fixtures.bonus9_perfect import steer
import json


def control(frame):
    row = frame.campaign
    if not row or row["level"].lower() != "bonus8":
        return ()
    if int(row["treasure"]) < 3:
        return approach(frame)
    if row["state"] != "3" or int(row["treasure"]) >= 9:
        return None
    player = frame.entities["PLAYER"][0]
    return steer({**row, "vx": player["vx"], "vz": player["vz"]}, 0., -4.2)


def verify(output):
    row = json.loads((output / "report.json").read_text())
    if (row["room"], row["state"], row["treasure"], row["score"], row["lives"]) != ("BA", "3", "9", "7500", "1"):
        raise ValueError("expected three interior pearls and six exterior gems with the original hat")
