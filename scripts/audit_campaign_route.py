#!/usr/bin/env python3
"""Extract the retail campaign's directed room and portal graph from WPR assets."""

import argparse
from collections import deque
import hashlib
import json
import math
from pathlib import Path
import re
import sys

from inventory_inputs import EXTRACTION, ROOT
from smoke_native_levels import parse_campaign

sys.path.insert(0, str(ROOT))
from src.formats.wpr import WprArchive, WprError


DIRECTIONS = ("NORTH", "SOUTH", "EAST", "WEST", "UP", "DOWN")
OPPOSITE = dict(zip(DIRECTIONS, ("SOUTH", "NORTH", "WEST", "EAST", "DOWN", "UP")))
STEM = re.compile(r"[A-Z0-9_!()~-]{1,8}\Z")


def lines(data):
    return [line.partition("#")[0].strip().upper()
            for line in data.decode("latin-1").splitlines() if line.strip("\x1a \t")]


def coordinates(fields):
    point = tuple(map(float, fields))
    if not all(math.isfinite(value) and abs(value) < 1e7 for value in point):
        raise ValueError("invalid room coordinate")
    return point


def read_rooms(data):
    rooms = {}
    for line in lines(data):
        fields = line.split()
        if fields and fields[0] == "ROOM":
            if (len(fields) != 11 or not all(STEM.fullmatch(name) for name in fields[1:2] + fields[5:])
                    or fields[1] in rooms):
                raise ValueError(f"invalid or duplicate LEV room: {line}")
            rooms[fields[1]] = (coordinates(fields[2:5]), dict(zip(DIRECTIONS, fields[5:])))
    if not rooms:
        raise ValueError("missing LEV room declarations")
    return rooms


def read_portals(data):
    portals = {}
    direction = None
    world = False
    for line in filter(None, lines(data)):
        fields = line.split()
        if not world and fields == ["WORLD_COORDS", "TRUE"]:
            world = True
        elif world and direction is None and fields[0] in DIRECTIONS and fields[1:] == ["{"]:
            direction = fields[0]
            polygon = []
        elif direction and fields[0] == "?" and len(fields) == 4 and len(polygon) < 32:
            polygon.append(coordinates(fields[1:]))
        elif direction and fields == ["}"] and len(polygon) >= 3:
            portals.setdefault(direction, []).append({
                "vertices": polygon,
                "vertex_mean": [round(sum(axis) / len(axis), 3) for axis in zip(*polygon)],
            })
            direction = None
        else:
            raise ValueError(f"unsupported POR directive: {line}")
    if not world or direction:
        raise ValueError("incomplete world-space portal")
    return portals


def actions(data, translation):
    """Find explicit GAME actions in room placements; do not expand RAT inheritance."""
    depth, object_depth, blocks = 0, None, {}
    position = None
    zone = None
    for line_no, original in enumerate(data.decode("latin-1").splitlines(), 1):
        line = original.partition("#")[0].strip().upper()
        if line.startswith("OBJECTS") and "{" in line:
            object_depth = depth + 2
        if depth == object_depth and line.startswith("OBJSTR OBJECT "):
            fields = line.split()[2:]
            position = coordinates(fields) if len(fields) == 15 else None
            zone = None
        if depth == object_depth and line.startswith("ZONE ZONE BOX "):
            fields = line.replace("(", " ").replace(")", " ").split()[3:]
            zone = coordinates(fields) if len(fields) == 6 else None
        if depth >= (object_depth or depth + 1):
            if line == "TYPE GAME":
                world = None
                if (position and zone and position[6:9] == (0, 0, 0)
                        and position[12:15] == (1, 1, 1)):
                    world = [round(value + translation[i % 3] + position[i % 3], 3)
                             for i, value in enumerate(zone)]
                blocks[depth] = {"rat_line": line_no, "game_action": "FINISH", "world_box": world}
            elif depth in blocks and line.startswith("CONTENTS "):
                blocks[depth]["game_action"] = line.split()[1]
        depth += line.count("{") - line.count("}")
        for closing in sorted((key for key in blocks if key > depth), reverse=True):
            action = blocks.pop(closing)
            if action["game_action"] in ("FINISH", "BOSS_SAVE"):
                yield action
        if object_depth is not None and depth < object_depth - 1:
            object_depth = None


def shortest(rooms, start, end):
    pending, visited = deque([[start]]), {start}
    while pending:
        path = pending.popleft()
        if path[-1] == end:
            return path
        for neighbor in rooms[path[-1]][1].values():
            if neighbor in rooms and neighbor not in visited:
                pending.append(path + [neighbor])
                visited.add(neighbor)
    return None


def report(archive_path, number, level, title, query=None):
    archive = WprArchive.open(archive_path)
    names = {entry.name.upper() for entry in archive.entries}
    lev_name = level.upper() + ".LEV"
    lev = archive.read(lev_name)
    rooms = read_rooms(lev)
    start = next(iter(rooms))
    portals, markers = {}, []
    for room, (translation, _) in rooms.items():
        por, rat = room + ".POR", room + ".RAT"
        if por in names:
            try:
                portals[room] = read_portals(archive.read(por))
            except ValueError as exc:
                raise ValueError(f"{por}: {exc}") from exc
        if rat in names:
            markers.extend(dict(room=room, rat=rat, **action)
                           for action in actions(archive.read(rat), translation))
    links = []
    for room, (_, directions) in rooms.items():
        for direction, neighbor in directions.items():
            if neighbor == "NULL":
                continue
            direct = portals.get(room, {}).get(direction)
            source = room + ".POR" if direct else None
            # Some edges have a polygon only on the neighboring side.
            if not direct and rooms.get(neighbor, (None, {}))[1].get(OPPOSITE[direction]) == room:
                direct = portals.get(neighbor, {}).get(OPPOSITE[direction])
                source = neighbor + ".POR" if direct else None
            links.append({"from": room, "direction": direction, "to": neighbor,
                          "declared_destination": neighbor in rooms, "polygon_source": source,
                          "polygons": direct or []})
    if query:
        origin, destination = (name.upper() for name in query)
        if origin not in rooms or destination not in rooms:
            raise ValueError(f"unknown room in {lev_name}: {origin} or {destination}")
        path = shortest(rooms, origin, destination)
        nodes = path or []
        steps = [next(link for link in links if link["from"] == a and link["to"] == b)
                 for a, b in zip(nodes, nodes[1:])]
        return {"campaign_stage": number, "level": level,
                "topology_only_path": path, "steps": steps}
    return {"campaign_stage": number, "level": level, "title": title,
            "lev": lev_name, "lev_sha256": hashlib.sha256(lev).hexdigest(),
            "first_declared_room": start, "rooms": list(rooms), "links": links,
            "actions": markers,
            "topology_only_paths": {marker["room"]: shortest(rooms, start, marker["room"])
                                    for marker in markers if marker["game_action"] == "FINISH"}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=EXTRACTION / "DATA")
    parser.add_argument("--stage", type=int, action="append", help="one-based campaign index (repeatable)")
    parser.add_argument("--path", nargs=2, metavar=("FROM", "TO"),
                        help="report just the topology and portals for a route in one stage")
    args = parser.parse_args()
    try:
        campaign = parse_campaign(args.data / "monte.ga0")
        selected = args.stage or [2, 3, 4, 5, 7]
        if args.path and len(selected) != 1:
            raise ValueError("--path needs exactly one --stage")
        if any(not 1 <= number <= len(campaign) for number in selected):
            raise ValueError("stage outside the retail campaign")
        output = []
        for number in selected:
            level, title, _ = campaign[number - 1]
            output.append(report(args.data / (level + ".wpr"), number, level, title, args.path))
    except (OSError, ValueError, WprError) as exc:
        parser.exit(1, f"campaign route audit: {exc}\n")
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
