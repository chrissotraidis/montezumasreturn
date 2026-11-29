"""Associate native treasure objects with portable IDs by their starting positions."""
import csv
from itertools import chain
import math


def position(entity):
    return tuple(float(entity[axis]) for axis in "xyz")


def match_treasures(native, host_entities, count, tolerance):
    candidates = [entity for entity in native if entity["active"] == "1" and entity["x"]]
    identities = {}
    with open(host_entities, newline="") as stream:
        rows = csv.DictReader(stream)
        first = next(rows)
        for row in chain((first,), rows):
            if row["tick"] != first["tick"]:
                break
            if row["id"] != "TREASURE":
                continue
            target = position(row)
            nearest = min(candidates, key=lambda entity: math.dist(position(entity), target))
            if math.dist(position(nearest), target) > tolerance or nearest["object"] in identities:
                raise ValueError("ambiguous native treasure at " + str(target))
            identities[nearest["object"]] = int(row["object"])
    if len(identities) != count:
        raise ValueError(f"expected {count} distinct native treasures")
    return identities

