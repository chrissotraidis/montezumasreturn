#!/usr/bin/env python3
"""Verify a live Temple pause and a working, saved touch-control edit."""

import argparse
import csv
import json
from pathlib import Path


def has_scan(row, scan):
    return scan in row["active_scans"].split(":")


def jump_control(path):
    layout = json.loads(path.read_text())
    return next(control for group in layout["groups"] for control in group["controls"]
                if control.get("label") == "JUMP")


def audit(trace, offsets, original_layout, saved_layout):
    with trace.open(newline="") as file:
        rows = list(csv.DictReader(file))
    moves = [i for i, row in enumerate(rows) if has_scan(row, "c8")]
    if len(moves) < 10 or moves[-1] + 8 >= len(rows):
        raise ValueError("expected Move before and after the editor, followed by release")
    first, last = moves[0], moves[-1]
    if not all(row["level"] == "t1" and row["room"] == "NGCAVE" and
               row["state"] == "3" and row["replay"] == "0" for row in rows[first:last + 9]):
        raise ValueError("expected original live Temple throughout")

    gaps = [(i, int(rows[i + 1]["elapsed_ms"]) - int(rows[i]["elapsed_ms"]))
            for i in range(first, last)]
    held = [(i, ms) for i, ms in gaps if ms >= 12000]
    if len(held) != 1:
        raise ValueError("expected one continuous editor hold across the Home Screen visit")
    i, wall_ms = held[0]
    before, after = rows[i:i + 2]
    excluded = offsets[1] - offsets[0]
    stage_advance = float(rows[i + 3]["stage_seconds"]) - float(before["stage_seconds"])
    if int(after["tick"]) != int(before["tick"]) + 1 or not 0 <= stage_advance < .16:
        raise ValueError("the original simulation advanced while editing")
    if abs(excluded - wall_ms) > 1000:
        raise ValueError("the raw game clock did not exclude the editor hold")
    if any(row["active_scans"] for row in rows[i + 2:i + 5] + rows[last + 1:last + 9]):
        raise ValueError("an original input remained held after the editor or the final touch")

    jumps = [j for j in range(i + 2, last) if has_scan(rows[j], "1d")]
    if len(jumps) < 4:
        raise ValueError("the moved Jump button did not reach the original game")
    jump_from = float(rows[jumps[0] - 1]["player_y"])
    rise = max(float(row["player_y"]) for row in rows[jumps[0]:jumps[-1] + 30]) - jump_from
    if rise < .25:
        raise ValueError("the original player did not rise after the moved Jump button")

    original, saved = jump_control(original_layout), jump_control(saved_layout)
    if any(original[k] != saved[k] for k in ("kind", "scancode")):
        raise ValueError("the editor changed the Jump binding rather than its position")
    if all(original[k] == saved[k] for k in ("anchor", "x", "y")):
        raise ValueError("the saved layout did not move the Jump button")
    return {"editor_wall_seconds": wall_ms / 1000, "guest_clock_excluded_seconds": excluded / 1000,
            "first_three_stage_steps_seconds": stage_advance, "jump_world_units": rise,
            "saved_jump_position": {k: saved[k] for k in ("anchor", "x", "y")}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("campaign", type=Path)
    parser.add_argument("saved_layout", type=Path)
    parser.add_argument("--clock-offsets", required=True, nargs=2, type=int,
                        metavar=("BEFORE_MS", "AFTER_MS"))
    parser.add_argument("--original-layout", type=Path,
                        default=Path(__file__).resolve().parents[2] / "port/layouts/keys.phone-portrait.json")
    args = parser.parse_args()
    try:
        print(json.dumps(audit(args.campaign, args.clock_offsets, args.original_layout,
                               args.saved_layout), indent=2))
    except (OSError, ValueError, KeyError, StopIteration) as error:
        parser.exit(1, f"Layout editor: {error}\n")
