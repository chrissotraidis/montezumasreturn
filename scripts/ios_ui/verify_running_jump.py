#!/usr/bin/env python3
"""Verify a running jump from a normal app's SDL log and retail game trace."""

import argparse
import csv
import json
import math
from pathlib import Path
import re


def require(condition, message):
    if not condition:
        raise ValueError(message)


def audit(directory):
    with (directory / "campaign.csv").open(newline="") as trace:
        rows = list(csv.DictReader(trace))
    scans = [set(row["active_scans"].split(":")) for row in rows]
    raw_events = re.findall(r"SDL_EVENT_FINGER_(DOWN|UP) \(timestamp=(\d+).*?fingerid=(\d+)",
                            (directory / "stderr.log").read_text(errors="replace"))
    events = []
    for event in raw_events:
        # XCTest may emit a zero-duration contact for an offset second path.
        # Keep the raw events and require the original guest scans separately.
        edge, timestamp, finger = event
        if edge == "UP" and events and events[-1] == ("DOWN", timestamp, finger):
            events.pop()
        else:
            events.append(event)
    require([edge for edge, _, _ in events] == ["DOWN", "DOWN", "UP", "UP"],
            "expected two held contacts with separate releases")
    require(events[0][2] == events[3][2] != events[1][2] == events[2][2],
            "the second finger must release while the first is still held")

    move = [i for i, keys in enumerate(scans) if "c8" in keys]
    jump = [i for i, keys in enumerate(scans) if "1d" in keys]
    require(move and len(jump) >= 5 and move[0] < jump[0] <= jump[-1] < move[-1],
            "expected forward, both original scans, then forward alone")
    require(set(jump).issubset(move) and len(jump) == jump[-1] - jump[0] + 1 and
            len(move) == move[-1] - move[0] + 1,
            "forward was interrupted during the jump")

    before = rows[jump[0] - 1]
    airborne = rows[jump[0]:move[-1] + 1]
    require(all(r["level"] == "t1" and r["room"] == "NGCAVE" and r["replay"] == "0" for r in airborne),
            "expected live Temple gameplay during the gesture")
    peak = max(airborne, key=lambda r: float(r["player_y"]))
    rise = float(peak["player_y"]) - float(before["player_y"])
    travel = math.hypot(*(float(peak[k]) - float(before[k]) for k in ("player_x", "player_z")))
    require(rise >= 0.4 and travel >= 0.4, "the original character did not jump forward")
    tail = len(rows) - move[-1] - 1
    require(tail >= 10, "expected at least ten unheld ticks after both releases")
    return {
        "raw_touch_events": raw_events,
        "held_contact_order": events,
        "move_ticks": [int(rows[i]["tick"]) for i in (move[0], move[-1])],
        "both_keys_ticks": [int(rows[i]["tick"]) for i in (jump[0], jump[-1])],
        "overlap_ticks": len(jump),
        "move_after_jump_release_ticks": move[-1] - jump[-1],
        "rise_at_peak": rise,
        "distance_to_airborne_peak": travel,
        "unheld_ticks_after_both_releases": tail,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="evidence directory with campaign.csv and stderr.log")
    args = parser.parse_args()
    try:
        print(json.dumps(audit(args.directory), indent=2))
    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f"running jump: {error}\n")
