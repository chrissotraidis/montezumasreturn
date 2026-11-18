#!/usr/bin/env python3
"""Compare host and ROM CSVs driven by the identical controller replay.

Requires every tick and state to agree, with a default 0.000002 tolerance
for six-decimal telemetry. This compares two new-engine executions, not
the new engine's movement fidelity against the original game.
"""
import argparse
import csv
import json
import math
from pathlib import Path


def compare(reference, actual, tolerance):
    with reference.open(newline="") as stream:
        expected = list(csv.DictReader(stream))
    with actual.open(newline="") as stream:
        observed = list(csv.DictReader(stream))
    result = dict(passed=bool(expected) and len(expected) == len(observed),
                  reference_ticks=len(expected), actual_ticks=len(observed), max_position_error=0.,
                  tolerance=tolerance)
    exact = ("tick", "room", "score", "state", "checkpoint", "treasure", "lives", "deaths")
    numeric = ("player_x", "player_y", "player_z", "yaw", "pitch", "health", "stage_seconds")
    for e, a in zip(expected, observed):
        distance = math.dist([float(e[k]) for k in numeric[:3]], [float(a[k]) for k in numeric[:3]])
        result["max_position_error"] = max(result["max_position_error"], distance)
        differences = [k for k in exact if e[k] != a[k]]
        differences += [k for k in numeric if not math.isfinite(float(a[k]))
                        or abs(float(e[k]) - float(a[k])) > tolerance]
        if differences:
            result["passed"] = False
            if "first_difference" not in result:
                result["first_difference"] = dict(tick=e["tick"],
                    fields={k: dict(reference=e[k], actual=a[k]) for k in differences})
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path)
    parser.add_argument("actual", type=Path)
    parser.add_argument("--tolerance", type=float, default=.000002)
    args = parser.parse_args()
    result = compare(args.reference, args.actual, args.tolerance)
    print(json.dumps(result, indent=2))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
