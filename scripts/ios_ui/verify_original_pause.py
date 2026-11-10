#!/usr/bin/env python3
"""Verify a continuous retail Temple session across the original Pause menu."""

import argparse
import csv
import json
import math
from pathlib import Path


def audit(path, minimum_pause):
    with path.open(newline="") as trace:
        rows = list(csv.DictReader(trace))

    def is_temple(row):
        return (row["level"] == "t1" and row["room"] == "NGCAVE" and
                row["state"] == "3" and row["replay"] == "0")

    def position(row):
        return tuple(float(row["player_" + axis]) for axis in "xyz")

    move = [i for i, row in enumerate(rows) if "c8" in row["active_scans"].split(":")]
    if len(move) < 10 or move[0] == 0 or move[-1] + 4 >= len(rows):
        raise ValueError("expected a Move hold and release in live Temple")
    first, last = move[0], move[-1]
    if len(move) != last - first + 1 or any(
            row["active_scans"] for row in rows[first - 1:first] + rows[last + 1:last + 5]):
        raise ValueError("Move input did not stay held or did not clear on release")

    gaps = [
        (int(after["elapsed_ms"]) - int(before["elapsed_ms"]), i)
        for i, (before, after) in enumerate(zip(rows[:first], rows[1:first]))
        if is_temple(before) and is_temple(after)
    ]
    wall_ms, i = max(gaps, default=(0, 0))
    if wall_ms < minimum_pause * 1000 or i + 3 >= first:
        raise ValueError("no original Temple pause before Move")
    relevant = rows[i:last + 5]
    if not all(map(is_temple, relevant)) or any(
            int(after["tick"]) != int(before["tick"]) + 1
            for before, after in zip(relevant, relevant[1:])):
        raise ValueError("the original Temple session did not continue in sequence")

    stage_step = float(rows[i + 3]["stage_seconds"]) - float(rows[i]["stage_seconds"])
    pause_distance = math.dist(position(rows[i]), position(rows[i + 1]))
    if not 0 <= stage_step < .2 or not 0 <= pause_distance <= .15:
        raise ValueError("the level clock or player position jumped across the pause")
    start, end = position(rows[first - 1]), position(rows[last + 1])
    distance = math.hypot(end[0] - start[0], end[2] - start[2])
    if not math.isfinite(distance) or distance < .5:
        raise ValueError("Move did not advance the player after resuming")

    return {"last_tick_before_pause": int(rows[i]["tick"]),
            "pause_wall_seconds": wall_ms / 1000,
            "first_three_stage_steps_seconds": stage_step,
            "move_ticks": len(move), "move_start": start, "move_end": end,
            "move_world_units": distance}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("campaign", type=Path)
    parser.add_argument("--min-seconds", type=float, default=3)
    args = parser.parse_args()
    if not math.isfinite(args.min_seconds) or args.min_seconds <= 0:
        parser.error("expected a positive finite minimum pause")
    try:
        print(json.dumps(audit(args.campaign, args.min_seconds), indent=2))
    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f"Original pause: {error}\n")
