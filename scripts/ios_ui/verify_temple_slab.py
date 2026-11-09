#!/usr/bin/env python3
"""Verify a touch-only ride and dismount on Temple's original rocking slab."""

import argparse
import csv
import json
import math
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_trace(directory, filename):
    with (directory / filename).open(newline="") as file:
        return list(csv.DictReader(file))


def stage(row):
    return float(row["stage_seconds"])


def position(row):
    return tuple(float(row[f"player_{axis}"]) for axis in "xyz")


def segments(rows, condition):
    """Consecutive rows matching a condition, without skipping intervening ticks."""
    segment = []
    for row in rows:
        if condition(row):
            segment.append(row)
        elif segment:
            yield segment
            segment = []
    if segment:
        yield segment


def span(values):
    values = list(values)
    return max(values) - min(values)


def audit(directory):
    rows = read_trace(directory, "campaign.csv")
    both = [group for group in segments(rows, lambda row: {"c8", "1d"}.issubset(
        row["active_scans"].split(":"))) if len(group) >= 5]
    require(len(both) == 2, "expected separate forward-plus-jump gestures onto and off the slab")
    board, leave = both
    board_time, leave_time = stage(board[0]), stage(leave[0])
    first = position(board[0])
    require(14.2 < first[1] < 14.6 and first[2] > 175,
            "the first jump did not start from the opening ledge")
    live = [row for row in rows if stage(row) >= board_time]
    require(all(row["level"] == "t1" and row["room"] == "NGCAVE" and row["state"] == "3"
                and row["replay"] == "0" and row["lives"] == "3" for row in live),
            "the crossing must stay in the original live Temple scene with all lives")
    log = (directory / "stderr.log").read_text(errors="replace")
    require(log.count("SDL_EVENT_FINGER_DOWN (") >= 7 and log.count("SDL_EVENT_FINGER_UP (") >= 7,
            "missing native touch presses or releases")

    models = [row for row in read_trace(directory, "entities.csv")
              if row["room"] == row["home_room"] == "NGCAVE" and row["m11"]
              and math.dist((float(row["x"]), float(row["y"]), float(row["z"])),
                            (-12.9113, 14.6996, 171.8429)) < .02]
    require(len({row["object"] for row in models}) == 1, "could not identify the original slab")
    slab = {row["tick"]: row for row in models}
    approach = [row for row in live if stage(board[-1]) < stage(row) < leave_time]
    ride = max(segments(approach, lambda row: not row["active_scans"] and
                        row["tick"] in slab and 15.2 < position(row)[1] < 16 and
                        170.4 < position(row)[2] < 172.2), key=len, default=[])
    require(ride, "no unheld motion on the slab")
    settled = [row for row in ride if stage(row) - stage(ride[0]) >= .55]
    require(settled and stage(settled[-1]) - stage(settled[0]) >= 1,
            "expected at least one second on the slab after movement input and coast")
    points = [position(row) for row in settled]
    local_heights = []
    for row, point in zip(settled, points):
        model = slab[row["tick"]]
        delta = [axis - float(model[key]) for axis, key in zip(point, "xyz")]
        # The second row of the original model's basis is its up direction.
        local_heights.append(math.fsum(value * float(model[key])
                                       for value, key in zip(delta, ("m10", "m11", "m12"))))
    vertical_travel = span(p[1] for p in points)
    require(vertical_travel > .035 and span(local_heights) < .004 and
            all(.80 < y < .85 for y in local_heights),
            "Max's feet did not track the tilting slab with the controls released")

    last = live[-1]
    ground = [row for row in live if stage(row) >= stage(last) - .65]
    final = position(last)
    require(stage(last) - leave_time > 1.3 and -12.8 < final[0] < -10.9 and
            16.45 < final[1] < 17.15 and 166.5 < final[2] < 168.25 and
            all(not row["active_scans"] and math.dist(position(row), final) < .03 for row in ground),
            f"Max did not settle on the far ledge: {final}")
    return {
        "ride_ticks": [int(settled[0]["tick"]), int(settled[-1]["tick"])],
        "unheld_ride_seconds_after_coast": stage(settled[-1]) - stage(settled[0]),
        "world_vertical_travel": vertical_travel,
        "world_horizontal_travel": math.dist(points[0][::2], points[-1][::2]),
        "slab_relative_height_variation": span(local_heights),
        "boarding_jump_ticks": [int(board[0]["tick"]), int(board[-1]["tick"])],
        "dismount_jump_ticks": [int(leave[0]["tick"]), int(leave[-1]["tick"])],
        "far_ledge": final,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="directory with campaign.csv, entities.csv, and stderr.log")
    args = parser.parse_args()
    try:
        print(json.dumps(audit(args.directory), indent=2))
    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f"Temple slab: {error}\n")
