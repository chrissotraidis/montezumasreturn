"""Reconstruct Temple slide face and edge contacts from the authored FUNNEL plane."""

import argparse
import csv
import math
from collections import Counter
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


def project_to_plane(point, frame):
    origin, u, v = frame
    relative = [p - o for p, o in zip(point, origin)]
    # The first dot product retains extended X and Z differences.
    relative[1] = float32(relative[1])
    return (float32(dot(relative, u)), float32(dot([float32(r) for r in relative], v)))


def world_point(point, frame):
    origin, u, v = frame
    x, y = point
    return tuple(float32(float32(o + float32(x*a)) + float32(y*b))
                 for o, a, b in zip(origin, u, v))


def room_faces(mesh, translation):
    for plane in mesh.planes:
        frame = plane_frame(plane, translation)
        for index in plane.face_heads:
            while index:
                face = mesh.faces[index - 1]
                if face.collide:
                    corners = []
                    for i in face.indices:
                        position = [float32(float32(x) + float32(t))
                                    for x, t in zip(mesh.vertices[i].xyz, translation)]
                        corners.append(project_to_plane(position, frame))
                    yield frame, corners
                index = face.next_coplanar_face


def closest_point(point, corners):
    sides = []
    candidates = []
    for start, end in zip(corners, corners[1:] + corners[:1]):
        dx, dy = (float32(b - a) for a, b in zip(start, end))
        length = math.hypot(dx, dy)
        if not length:
            continue
        ux, uy = float32(dx / length), float32(dy / length)
        rx, ry = (float32(p - a) for p, a in zip(point, start))
        sides.append(rx*uy - ry*ux)
        along = float32(rx*ux + ry*uy)
        if along <= 0:
            candidates.append(start)
        elif along >= length:
            candidates.append(end)
        else:
            candidates.append((float32(start[0] + float32(along*ux)),
                               float32(start[1] + float32(along*uy))))
    if not candidates:
        return corners[0], "vertex"
    if len(sides) == 3 and (min(sides) >= 0 or max(sides) <= 0) and any(sides):
        return point, "face"
    closest = min(candidates, key=lambda candidate: math.dist(point, candidate))
    return closest, "vertex" if closest in corners else "edge"


def compare(directory, faces):
    with (directory / "steps.csv").open() as stream:
        steps = list(csv.DictReader(stream))
    observed = [Counter() for row in steps]
    with (directory / "planes.csv").open() as stream:
        for contact in csv.DictReader(stream):
            i = int(contact["sweep"])
            if not 0 <= i < len(steps) or contact["tick"] != steps[i]["tick"]:
                raise ValueError(f"{directory}: invalid contact sweep {i}")
            observed[i][tuple(float32(contact["p"+k]) for k in "xyz")] += 1
    kinds = Counter()
    for i, row in enumerate(steps):
        center = [float32(row[k]) for k in "xyz"]
        predicted = Counter()
        for frame, corners in faces:
            closest, kind = closest_point(project_to_plane(center, frame), corners)
            point = world_point(closest, frame)
            if math.dist(center, point) < 0.5:
                predicted[point] += 1
                kinds[kind] += 1
        if predicted != observed[i] or sum(predicted.values()) != int(row["contacts"]):
            raise ValueError(f"{directory}: contact points disagree at sweep {i}")
    if not kinds["face"] or not kinds["edge"]:
        raise ValueError(f"{directory}: expected both face and edge contacts")
    print(f"{directory.name}: matched {len(steps)} sweeps, contacts {dict(kinds)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("captures", nargs="+", type=Path)
    args = parser.parse_args()
    archive = WprArchive.open(args.archive)
    level = parse_level(archive.read("T1.LEV"))
    room = next(r for r in level.rooms if r.name == "FUNNEL")
    mesh = parse_static_vrx(archive.read("FUNNEL.VRX"))
    faces = list(room_faces(mesh, room.translation))
    for capture in args.captures:
        compare(capture, faces)
