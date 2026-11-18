#!/usr/bin/env python3
"""Check ROM room-music requests against the converted RAT cues and route."""
import argparse
import csv
import json
from pathlib import Path
import re
import struct
import sys


def check(assets, route, log):
    manifest = json.loads((assets / "manifest.json").read_text())
    rooms = {row["room"].upper(): i for i, row in enumerate(manifest["rooms"])}
    data = (assets / "music.bin").read_bytes()
    if data[:8] != b"MR64MU01" or struct.unpack_from(">H", data, 8)[0] != len(rooms):
        raise ValueError("music/room metadata mismatch")
    cues = [struct.unpack_from(">h", data, 16 + 8 * i)[0] for i in range(len(rooms))]
    expected, actual = [], []
    last_room, playing = -1, -1
    with route.open() as stream:
        for row in csv.DictReader(stream):
            room = rooms[row["room"].upper()]
            if room == last_room:
                continue
            last_room = room
            cue = cues[room]
            if cue == -1 or (cue >= 0 and cue == playing):
                continue
            expected.append((room, cue))
            playing = -1 if cue == -2 else cue
    for line in log.read_text().splitlines():
        match = re.match(r"MR64 music room=(\d+) (?:track=(\d+)|stop)", line)
        if match:
            actual.append((int(match[1]), int(match[2]) if match[2] else -2))
    return dict(passed=actual == expected, expected=expected, actual=actual)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("assets", type=Path)
    parser.add_argument("route", type=Path)
    parser.add_argument("log", type=Path)
    args = parser.parse_args()
    result = check(args.assets, args.route, args.log)
    print(json.dumps(result, indent=2))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
