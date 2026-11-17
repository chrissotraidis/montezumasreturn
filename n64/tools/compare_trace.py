#!/usr/bin/env python3
"""Compare an N64 run's MR64T lines with a native reference trace.csv.

Prints the first tick where position or yaw leaves tolerance, error
percentiles, and a JSON summary. Tick numbers are the recording's ticks.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path
import sys


def load_n64(path: Path) -> dict[int, tuple[float, ...]]:
    rows = {}
    for line in path.read_text(errors="replace").splitlines():
        if line.startswith("MR64T "):
            parts = line.split()
            rows[int(parts[1])] = tuple(float(v) for v in parts[2:6])
    return rows


def load_reference(path: Path, ticks: int) -> dict[int, tuple[float, ...]]:
    rows = {}
    with path.open(newline="") as file:
        for row in csv.DictReader(file):
            tick = int(row["tick"])
            if tick in rows or tick > ticks:
                break
            rows[tick] = (float(row["player_x"]), float(row["player_y"]), float(row["player_z"]),
                          float(row["yaw"]))
    return rows


def angle(a: float, b: float) -> float:
    return abs((a - b + math.pi) % (2 * math.pi) - math.pi)


def compare(n64, ref, tolerance: float, yaw_tolerance: float, start: int, end: int,
            offset: int = 1) -> dict:
    errors, first_out = [], None
    for tick in range(start, end + 1):
        if tick not in n64 or tick + offset not in ref:
            continue
        a, b = n64[tick], ref[tick + offset]
        err = math.dist(a[:3], b[:3])
        yaw = angle(a[3], b[3])
        errors.append(err)
        if first_out is None and (err > tolerance or yaw > yaw_tolerance):
            first_out = {"tick": tick, "position_error": round(err, 4), "yaw_error": round(yaw, 4),
                         "n64": [round(v, 3) for v in a], "reference": [round(v, 3) for v in b]}
    errors.sort()
    pick = lambda q: round(errors[min(len(errors) - 1, int(q * len(errors)))], 4) if errors else None
    return {"ticks": len(errors), "first_out_of_tolerance": first_out,
            "median": pick(.5), "p90": pick(.9), "max": pick(1.0)}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("n64_log", type=Path)
    parser.add_argument("reference", type=Path)
    parser.add_argument("--ticks", type=int, default=5013)
    parser.add_argument("--start", type=int, default=1)
    parser.add_argument("--end", type=int)
    parser.add_argument("--tolerance", type=float, default=0.25)
    parser.add_argument("--yaw-tolerance", type=float, default=0.1)
    parser.add_argument("--offset", type=int, default=1,
                        help="reference row for N64 tick n is n + offset (the native trace "
                             "records the state at the start of each tick)")
    args = parser.parse_args()
    n64 = load_n64(args.n64_log)
    ref = load_reference(args.reference, args.ticks + args.offset)
    result = compare(n64, ref, args.tolerance, args.yaw_tolerance, args.start,
                     args.end or args.ticks, args.offset)
    print(json.dumps(result, indent=2))
    return 0 if result["first_out_of_tolerance"] is None else 1


if __name__ == "__main__":
    sys.exit(main())
