"""Verify the native and six-room MIPS swim outcomes and report the fidelity gaps."""
import argparse
import csv
from itertools import groupby
import json
from pathlib import Path


def outcome(path, *, pearls, telemetry):
    with path.open(newline="") as data:
        rows = list(csv.DictReader(data))
    rooms = tuple(k for k, _ in groupby(r["room"] for r in rows))
    route = ("WENTER", "HICHAIR", "DRAIN", "ARCH", "BREATH", "DOME")
    if rooms != route:
        raise ValueError(f"{path}: unexpected rooms {rooms}")
    # Native capture may continue idling after the first replenished breath.
    finish = next((i for i, r in enumerate(rows) if r["room"] == "DOME"
                   and float(r["player_y"]) > -.25
                   and (not telemetry or (r["locomotion"] == "3" and float(r["air"]) > .99))), None)
    if finish is None:
        raise ValueError(f"{path}: did not reach the breathable DOME surface")
    rows = rows[:finish + 1]
    end = rows[-1]
    if (int(end["treasure"]) != pearls or int(end["score"]) != 500 * pearls
            or not all(int(r["lives"]) == 3 for r in rows)
            or float(end["health"]) <= 0):
        raise ValueError(f"{path}: unexpected pickups, score or survival")
    if telemetry and not any(r["room"] == "ARCH" and r["locomotion"] == "2"
                             and float(r["air"]) < .1 for r in rows):
        raise ValueError(f"{path}: missing underwater passage")
    return {k: end[k] for k in ("tick", "room", "score", "health", "treasure", "lives")}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("native", "host", "mips"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    print(json.dumps({name: outcome(getattr(args, name), pearls=5 if name == "native" else 2,
                                    telemetry=name != "mips") for name in vars(args)}, indent=2))
