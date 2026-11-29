"""Verify the native roller approach and first three earned pearls."""
from dataclasses import replace
import os

from fixtures.bonus8_drum_crossing import control as cross_drums
from fixtures.bonus_native_treasures import match_treasures

identities = {}


def control(frame):
    if not frame.campaign or frame.campaign["level"].lower() != "bonus8":
        return ()
    row = dict(frame.campaign)
    if row["state"] != "3" or int(row["treasure"]) >= 3:
        return None
    player = frame.entities["PLAYER"][0]
    for axis in ("vx", "vy", "vz"):
        row[axis] = player[axis]
    row["tick"] = str(1 + round(float(row["stage_seconds"]) / .016))
    native = [item for item in frame.entities.get("", ()) if item.get("is_treasure") == "1"]
    if not identities:
        identities.update(match_treasures(native, os.environ["MR64_ROLLER_HOST_ENTITIES"], 48, .65))
    pearls = [dict(item, object=identities[item["object"]]) for item in native
              if item["active"] == "1" and item["enabled"] == "1"]
    return cross_drums(replace(frame, campaign=row, entities={"TREASURE": pearls}))


def verify(output):
    import json
    row = json.loads((output / "report.json").read_text())
    if (row["room"], row["state"], row["treasure"], row["score"], row["lives"]) != ("BA", "3", "3", "1500", "1"):
        raise ValueError("native roller approach did not earn three pearls with the original hat")
