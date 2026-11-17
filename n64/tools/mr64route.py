#!/usr/bin/env python3
"""Write the reference path from a native trace.csv as N64 autopilot waypoints.

Output (big-endian): "MR64WP01", u32 count, then f32 x y z per waypoint.
Derived from a run of the original game; stays in build/.
"""
import argparse
import csv
import math
from pathlib import Path
import struct


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("trace", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--ticks", type=int, default=5013)
    parser.add_argument("--from-tick", type=int, default=1, help="first reference tick of the path")
    parser.add_argument("--spacing", type=float, default=0.5, help="minimum distance between points")
    args = parser.parse_args()
    points = []
    with args.trace.open(newline="") as file:
        for row in csv.DictReader(file):
            if int(row["tick"]) > args.ticks or (points and int(row["tick"]) == 1):
                break
            if int(row["tick"]) < args.from_tick:
                continue
            p = (float(row["player_x"]), float(row["player_y"]), float(row["player_z"]))
            if not points or math.dist(points[-1], p) >= args.spacing:
                points.append(p)
    out = bytearray(b"MR64WP01" + struct.pack(">I", len(points)))
    for p in points:
        out += struct.pack(">3f", *p)
    args.output.write_bytes(out)
    print(f"{len(points)} waypoints")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
