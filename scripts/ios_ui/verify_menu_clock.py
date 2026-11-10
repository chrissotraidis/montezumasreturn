#!/usr/bin/env python3
"""Verify live Temple timing across the UIKit menu and Control Guide."""

import argparse
import csv
import json
from pathlib import Path


def audit(path):
    with path.open(newline="") as trace:
        rows = list(csv.DictReader(trace))
    move = [i for i, row in enumerate(rows) if "c8" in row["active_scans"].split(":")]
    if not move or move[-1] + 10 >= len(rows):
        raise ValueError("expected Move followed by at least ten frames with both controls released")
    relevant = rows[move[0]:move[-1] + 10]
    if not all(row["level"] == "t1x" and row["room"] == "PLACEX"
               and row["state"] == "3" and row["replay"] == "0" for row in relevant):
        raise ValueError("expected live gameplay in the original Temple arena")
    stage = lambda row: float(row["stage_seconds"])
    gaps = []
    for i in range(move[0], move[-1]):
        before, after = rows[i:i + 2]
        wall = (int(after["elapsed_ms"]) - int(before["elapsed_ms"])) / 1000
        if wall < 3:
            continue
        dt = stage(after) - stage(before)
        settled = stage(rows[i + 3]) - stage(before)
        if int(after["tick"]) - int(before["tick"]) != 1 or not 0 <= settled < .16:
            raise ValueError(f"game advanced by {settled:.3f}s across the menu and next two ticks")
        # The guest may have polled input before it reached the host
        # callback that opened Menu. That in-flight tick may finish with
        # its prior scans, but subsequent polls must be neutral.
        old_scans = set(before["active_scans"].split(":"))
        resumed_scans = set(after["active_scans"].split(":")) - {""}
        if (after["pressed_scans"] or not resumed_scans.issubset(old_scans)
                or any(row["active_scans"] for row in rows[i + 2:i + 5])):
            raise ValueError("a held input survived the next original input poll after the menu")
        gaps.append({"last_tick_before_pause": int(before["tick"]), "wall_seconds": wall,
                     "first_stage_step_seconds": dt, "three_stage_steps_seconds": settled})
    if len(gaps) != 2:
        raise ValueError("expected two independent freezes between the Move presses")
    if any(row["active_scans"] for row in rows[move[-1] + 1:]):
        raise ValueError("a key remained held after the final release")
    return {"pauses": gaps, "first_move_tick": int(rows[move[0]]["tick"]),
            "last_move_tick": int(rows[move[-1]]["tick"])}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("campaign", type=Path, help="gameplay trace from the menu clock plan")
    args = parser.parse_args()
    try:
        print(json.dumps(audit(args.campaign), indent=2))
    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f"Menu clock: {error}\n")
