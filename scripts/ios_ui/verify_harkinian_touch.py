#!/usr/bin/env python3
"""Check that the Harkinian Pad touch plan reached the original Temple controls."""

import argparse
import csv
from pathlib import Path


def verify(path, device):
    with path.open(newline="") as trace:
        rows = list(csv.DictReader(trace))
    actions = [("Walk", "c8"), ("Jump", "1d")]
    if device == "iphone":
        actions.append(("Strafe right", "2d"))
    actions.append(("Start", "01"))
    if device == "iphone":
        actions.append(("Punch", "2a"))

    last = -1
    for name, scan in actions:
        ticks = [i for i, row in enumerate(rows) if scan in row["active_scans"].split(":")]
        if not ticks or ticks[0] <= last or ticks[-1] + 1 >= len(rows):
            raise ValueError(f"{name}: expected a distinct press and release in plan order")
        if any(rows[i]["level"] != "t1" or rows[i]["replay"] != "0" for i in ticks):
            raise ValueError(f"{name}: expected input during live Temple gameplay")
        last = ticks[-1]
        print(f"{name}: {len(ticks)} original ticks")
    if rows[-1]["active_scans"]:
        raise ValueError("expected neutral controls at the end of the plan")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("device", choices=("iphone", "ipad"))
    parser.add_argument("trace", type=Path)
    args = parser.parse_args()
    try:
        verify(args.trace, args.device)
    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f"Touch trace: {error}\n")
