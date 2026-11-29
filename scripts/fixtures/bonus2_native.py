"""Run the WHIRL collection route against the original native game's clock."""
from dataclasses import replace
import os

from fixtures.bonus2_whirl import Whirl
from fixtures.bonus_native_treasures import match_treasures


route = Whirl()
identities = {}


def control(frame):
    if not frame.campaign or frame.campaign["level"].lower() != "bonus2":
        return ()
    row = dict(frame.campaign)
    if row["state"] != "3" or int(row["treasure"]) == 82:
        return None
    native = frame.entities.get("", ())
    if not identities:
        identities.update(match_treasures(native, os.environ["MR64_WHIRL_HOST_ENTITIES"], 82, .85))
    items = [dict(entity, object=identities[entity["object"]]) for entity in native
             if entity["object"] in identities and entity["active"] == "1"]
    player = frame.entities["PLAYER"][0]
    row.update(vx=player["vx"], vz=player["vz"])
    del row["treasure_total"]
    return route.control(replace(frame, campaign=row, entities={"TREASURE": items}))
