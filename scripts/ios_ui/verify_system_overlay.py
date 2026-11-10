#!/usr/bin/env python3
"""Check the original Temple trace across two iOS interruptions."""

import argparse
import csv
import json
from pathlib import Path


def audit(path, clock_offsets):
    with path.open(newline="") as trace:
        rows = list(csv.DictReader(trace))
    bursts = []
    for i, row in enumerate(rows):
        if "c8" in row["active_scans"].split(":"):
            if not bursts or i != bursts[-1][-1] + 1:
                bursts.append([])
            bursts[-1].append(i)
    if len(bursts) != 3 or bursts[-1][-1] + 10 >= len(rows):
        raise ValueError("expected three independent Move presses with a final release")
    relevant = rows[bursts[0][0]:bursts[-1][-1] + 10]
    if not all(row["level"] == "t1" and row["room"] == "NGCAVE" and
               row["state"] == "3" and row["replay"] == "0" for row in relevant):
        raise ValueError("expected original live Temple gameplay throughout")

    gaps = []
    for (earlier, later), name in zip(zip(bursts, bursts[1:]),
                                      ("Control Center", "Control Guide with Home interruption")):
        holds = []
        for i in range(earlier[-1], later[0]):
            before, after = rows[i:i + 2]
            wall = (int(after["elapsed_ms"]) - int(before["elapsed_ms"])) / 1000
            if wall >= 5:
                holds.append((i, wall))
        if len(holds) != 1:
            raise ValueError(f"{name}: expected one uninterrupted hold in the original game")
        i, wall = holds[0]
        before, after = rows[i:i + 2]
        stage_steps = float(rows[i + 3]["stage_seconds"]) - float(before["stage_seconds"])
        if int(after["tick"]) != int(before["tick"]) + 1 or not 0 <= stage_steps < .16:
            raise ValueError(f"{name}: original ticks or stage time advanced during the hold")
        if any(row["active_scans"] for row in rows[i + 2:i + 5]):
            raise ValueError(f"{name}: original input remained held after resume")
        gaps.append({"surface": name, "last_tick_before_pause": int(before["tick"]),
                     "wall_seconds": wall, "first_simulation_step_seconds": float(after["sim_dt"]),
                     "three_stage_steps_seconds": stage_steps})
    if any(row["active_scans"] for row in rows[bursts[-1][-1] + 1:bursts[-1][-1] + 10]):
        raise ValueError("input remained held after the last touch")
    excluded = (clock_offsets[1] - clock_offsets[0]) / 1000
    if abs(excluded - sum(gap["wall_seconds"] for gap in gaps)) > 1:
        raise ValueError("the raw guest clock did not exclude both system holds")
    return {"pauses": gaps, "guest_clock_excluded_seconds": excluded,
            "move_bursts": [len(burst) for burst in bursts]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("campaign", type=Path)
    parser.add_argument("--clock-offsets", required=True, nargs=2, type=int,
                        metavar=("BEFORE_MS", "AFTER_MS"),
                        help="wall minus guest clock before and after the touch plan")
    args = parser.parse_args()
    try:
        print(json.dumps(audit(args.campaign, args.clock_offsets), indent=2))
    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f"System overlay: {error}\n")
