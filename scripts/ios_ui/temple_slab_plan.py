#!/usr/bin/env python3
"""Generate iPhone 17 Pro portrait touches from Temple's settled opening pose."""

import argparse
import csv
import json
from pathlib import Path


CONTROLS = {"up": (.184, .816), "strafe": (.295, .869),
            "right": (.953, .869), "jump": (.132, .746)}


def limited(value, low, high):
    return max(low, min(value, high))


def contact(key):
    x, y = CONTROLS[key]
    return {"x": x, "y": y}


def hold(key, seconds, name):
    return {"kind": "hold", "name": name, "seconds": seconds, **contact(key)}


def pair(first, seconds, second, delay, second_seconds, name):
    return {"kind": "hold_pair", "name": name, "seconds": seconds, **contact(first),
            **{f"second_{key}": value for key, value in contact(second).items()},
            "second_offset": delay, "second_seconds": second_seconds}


def wait(seconds):
    return {"kind": "wait", "seconds": seconds}


def screenshot(name):
    return {"kind": "screenshot", "name": name}


def make_plan(row, ride_seconds):
    x, y, z = (float(row[f"player_{axis}"]) for axis in "xyz")
    if not (row["level"] == "t1" and row["room"] == "NGCAVE" and row["state"] == "3"
            and row["replay"] == "0" and not row["active_scans"]
            and abs(float(row["yaw"])) < .01 and float(row["stage_seconds"]) >= 12
            and -16.8 < x < -15 and 13.6 < y < 13.8 and 176.3 < z < 177.4):
        raise ValueError(f"expected Max at rest on the opening cave floor, found {(x, y, z)}")

    # The original fall can stop at slightly different x/z positions with
    # the real-time clock. Adjust only the two setup touches from that pose.
    align = limited(.10 + .20 * (z - 176.93), .055, .16)
    strafe = limited(.112 + .065 * (-15.474 - x), .085, .24)
    return {"bundle_id": "local.montezumas-return.native", "orientation": "portrait",
            "relaunch": False, "actions": [
                screenshot("Opening cave floor"),
                hold("up", align, "Align with the east ledge"),
                wait(.55),
                pair("jump", .19, "strafe", .018, strafe, "Jump from rest, then strafe in the air"),
                wait(.65),
                screenshot("First ledge"),
                hold("right", .09, "Aim at the rocking slab"),
                wait(.35),
                pair("up", 1.22, "jump", .14, 1.02, "Jump from the first ledge onto the slab"),
                wait(ride_seconds),
                screenshot("After riding the slab with no contacts"),
                hold("right", .075, "Aim at the far ledge"),
                wait(.4),
                pair("up", .87, "jump", .12, .70, "Jump from the moving slab to the far ledge"),
                wait(.75),
                screenshot("After landing on the far ledge"),
            ]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("campaign", type=Path, help="live campaign.csv after the opening fall")
    parser.add_argument("--ride-seconds", type=float, default=6.65,
                        help="hands-off wait before aiming for the far ledge (default: %(default)s)")
    args = parser.parse_args()
    if not 1 <= args.ride_seconds <= 15:
        parser.error("--ride-seconds must be between 1 and 15")
    try:
        with args.campaign.open(newline="") as file:
            row = next(row for row in reversed(list(csv.DictReader(file)))
                       if row.get("pressed_scans") is not None)
        print(json.dumps(make_plan(row, args.ride_seconds), indent=2))
    except (OSError, ValueError, KeyError, StopIteration) as error:
        parser.exit(1, f"Temple slab plan: {error}\n")
