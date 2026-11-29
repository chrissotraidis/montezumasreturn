"""Supply the original TRAP player and treasure observations to the shared route."""
from dataclasses import replace
import os

from fixtures.bonus3_trap import Trap
from fixtures.bonus_native_treasures import match_treasures


route = Trap()
identities = {}


def control(frame):
    if not frame.campaign or frame.campaign["level"].lower() != "bonus3":
        return ()
    row = dict(frame.campaign)
    if row["state"] != "3":
        return None
    player = frame.entities["PLAYER"][0]
    for axis in ("vx", "vy", "vz"):
        row[axis] = player[axis]
    row["tick"] = str(1 + round(float(row["stage_seconds"]) / .016))
    row["rope_horizontal"] = "1" if row["locomotion"] == "5" else "0"
    native = [item for item in frame.entities.get("", ()) if item.get("is_treasure") == "1"]
    if not identities:
        identities.update(match_treasures(native, os.environ["MR64_TRAP_HOST_ENTITIES"], 58, .6))
    items = [dict(item, object=identities[item["object"]]) for item in native
             if item["active"] == "1" and item["enabled"] == "1"]
    return route.control(replace(frame, campaign=row, entities={"TREASURE": items}))
