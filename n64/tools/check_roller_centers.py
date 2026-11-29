#!/usr/bin/env python3
"""Compare Bonus 8's revolving pickups by stable object identity across a native trace."""
import argparse
from collections import defaultdict
import csv
import json
import math
from pathlib import Path


def centers(path, native):
    ticks = defaultdict(dict)
    with path.open(newline="") as source:
        for row in csv.DictReader(source):
            pickup = row["is_treasure"] == "1" if native else row["id"] == "TREASURE"
            if pickup:
                objects = ticks[int(row["tick"])]
                key = row["object"]
                if key in objects:
                    raise ValueError(f"duplicate pickup {key}")
                objects[key] = tuple(float(row[axis]) for axis in "xyz")
    return ticks


def compare(native_path, host_path, campaign_path):
    native, host = centers(native_path, True), centers(host_path, False)
    # The host emits the pre-input state. Retail samples after each input.
    first = host[2]
    mapping = {key: min(first, key=lambda item: math.dist(position, first[item]))
               for key, position in native[1].items()}
    if len(set(mapping.values())) != 48 or len(mapping) != 48:
        raise ValueError("expected 48 distinct corresponding pickup centers")
    with campaign_path.open(newline="") as source:
        states = {int(row["tick"]): row["state"] for row in csv.DictReader(source)}
    if set(states) != set(native):
        raise ValueError("native state and entity ticks differ")
    playing = []
    terminal = []
    for tick in range(1, max(native) + 1):
        original, port = native[tick], host[tick + 1]
        if original.keys() != mapping.keys() or set(port) != set(mapping.values()):
            raise ValueError(f"incomplete pickup set at native tick {tick}")
        error = max(math.dist(point, port[mapping[key]]) for key, point in original.items())
        (playing if states[tick] == "3" else terminal).append(error)
    worst = max(playing)
    if worst > .001:
        raise ValueError(f"pickup trajectory diverged by {worst}")
    return dict(playing_ticks=len(playing), pickups=len(mapping), comparisons=len(playing)*len(mapping),
                max_distance=worst, terminal_tick_errors=terminal)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("native", type=Path)
    parser.add_argument("host", type=Path)
    parser.add_argument("native_campaign", type=Path)
    args = parser.parse_args()
    print(json.dumps(compare(args.native, args.host, args.native_campaign), indent=2))
