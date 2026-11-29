"""Run the WHIRL collection route against the original native game's clock."""
import csv
from dataclasses import replace
from itertools import chain
import math
import os

from fixtures.bonus2_whirl import Whirl


def position(entity):
    return tuple(float(entity[axis]) for axis in "xyz")


def match_treasures(native):
    candidates = [entity for entity in native if entity["active"] == "1" and entity["x"]]
    identities = {}
    with open(os.environ["MR64_WHIRL_HOST_ENTITIES"], newline="") as stream:
        rows = csv.DictReader(stream)
        first = next(rows)
        for row in chain((first,), rows):
            if row["tick"] != first["tick"]:
                break
            if row["id"] != "TREASURE":
                continue
            target = position(row)
            nearest = min(candidates, key=lambda entity: math.dist(position(entity), target))
            if math.dist(position(nearest), target) > .85 or nearest["object"] in identities:
                raise ValueError("ambiguous native WHIRL treasure at " + str(target))
            identities[nearest["object"]] = int(row["object"])
    if len(identities) != 82:
        raise ValueError("expected 82 distinct WHIRL treasures")
    return identities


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
        identities.update(match_treasures(native))
    items = [dict(entity, object=identities[entity["object"]]) for entity in native
             if entity["object"] in identities and entity["active"] == "1"]
    player = frame.entities["PLAYER"][0]
    row.update(vx=player["vx"], vz=player["vz"])
    del row["treasure_total"]
    return route.control(replace(frame, campaign=row, entities={"TREASURE": items}))
