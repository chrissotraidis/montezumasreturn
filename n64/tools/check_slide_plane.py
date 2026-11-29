"""Reconstruct first-face Temple contact points from the authored FUNNEL plane."""

import argparse
import csv
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from n64.tools.check_slide_positions import float32
from src.formats.temple import parse_level, parse_static_vrx
from src.formats.wpr import WprArchive


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def plane_frame(plane, translation):
    normal = [-float32(x) for x in plane.normal]
    point = [float32(float32(x) + float32(t)) for x, t in zip(plane.point, translation)]
    distance = float32(dot(normal, point))
    origin = [float32(x * distance) for x in normal]
    axis = min(range(3), key=lambda k: abs(normal[k]))
    u = [float32(int(k == axis) - normal[k] * normal[axis]) for k in range(3)]
    length = math.hypot(*u)
    u = [float32(x / length) for x in u]
    v = [float32(normal[(k+1)%3] * u[(k+2)%3] - normal[(k+2)%3] * u[(k+1)%3])
         for k in range(3)]
    return origin, u, v


def project(center, origin, u, v):
    relative = [p - o for p, o in zip(center, origin)]
    # The first dot product retains extended X and Z differences.
    relative[1] = float32(relative[1])
    x = float32(dot(relative, u))
    y = float32(dot([float32(r) for r in relative], v))
    return [float32(float32(o + float32(x*a)) + float32(y*b)) for o, a, b in zip(origin, u, v)]


def compare(directory, mesh, translation):
    with (directory / "steps.csv").open() as stream:
        steps = list(csv.DictReader(stream))
    with (directory / "planes.csv").open() as stream:
        contacts = list(csv.DictReader(stream))
    if not contacts:
        raise ValueError(f"{directory}: missing contacts")

    def normal(row):
        return [float32(row["n" + k]) for k in "xyz"]

    first = normal(contacts[0])
    candidates = [p for p in mesh.planes if math.dist(first, [-x for x in p.normal]) < .001]
    if len(candidates) != 1:
        raise ValueError(f"{directory}: ambiguous first slide plane")
    plane = candidates[0]
    frame = plane_frame(plane, translation)
    count = 0
    for contact in contacts:
        if math.dist(normal(contact), [-x for x in plane.normal]) >= .001:
            continue
        row = steps[int(contact["sweep"])]
        got = project([float32(row[k]) for k in "xyz"], *frame)
        if got != [float32(contact["p" + k]) for k in "xyz"]:
            raise ValueError(f"{directory}: contact point differs at sweep {contact['sweep']}")
        count += 1
    print(f"{directory.name}: all {count} first-face contact points matched")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("captures", nargs="+", type=Path)
    args = parser.parse_args()
    archive = WprArchive.open(args.archive)
    level = parse_level(archive.read("T1.LEV"))
    room = next(r for r in level.rooms if r.name == "FUNNEL")
    mesh = parse_static_vrx(archive.read("FUNNEL.VRX"))
    for capture in args.captures:
        compare(capture, mesh, room.translation)
