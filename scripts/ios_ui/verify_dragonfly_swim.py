#!/usr/bin/env python3
"""Verify the original underwater input, ascent, and air refill."""

import argparse
import csv
import json
import math
from pathlib import Path


def audit(path):
    with path.open(newline="") as trace:
        rows = list(csv.DictReader(trace))

    def input_span(scan, start):
        first = next((i for i in range(start, len(rows)) if rows[i]["active_scans"] == scan), None)
        if first is None or rows[first]["room"] != "HICHAIR" or rows[first]["locomotion"] != "2":
            raise ValueError(f"missing underwater input {scan}")
        release = next((i for i in range(first + 1, len(rows)) if rows[i]["active_scans"] != scan), None)
        if release is None or release - first < 10 or rows[release]["active_scans"]:
            raise ValueError(f"expected a held input and neutral release for {scan}")
        return first, release

    if not rows or rows[0]["room"] != "WENTER":
        raise ValueError("expected the original Dragonfly Dungeon opening")
    tilt, tilt_end = input_span("d0", 0)
    swim, swim_end = input_span("1d", tilt_end)
    start, launch = rows[tilt], rows[swim]
    if not (-1.6 <= float(start["pitch"]) < -1 and 1.3 < float(launch["pitch"]) <= 1.6):
        raise ValueError("Move did not aim Max upward while submerged")
    surface = next((row for row in rows[swim:swim_end] if row["locomotion"] == "3"
                    and .99 <= float(row["air"]) <= 1), None)
    if surface is None:
        raise ValueError("Jump did not reach the surface and refill air before release")
    rise = float(surface["player_y"]) - float(launch["player_y"])
    if not (math.isfinite(rise) and rise >= 3 and 0 < float(launch["air"]) < .95):
        raise ValueError("expected an underwater ascent from a depleted air supply")
    if any(row["level"] != "water" or row["replay"] != "0" or row["campaign_enabled"] != "0"
           or row["state"] != "3" or row["lives"] != "3" or int(row["tick"]) != tick
           for tick, row in enumerate(rows[:swim_end + 1], 1)):
        raise ValueError("expected uninterrupted original gameplay from the opening")
    return {"room": surface["room"], "tilt_tick": int(start["tick"]),
            "pitch_before": float(start["pitch"]), "pitch_after": float(launch["pitch"]),
            "rise_world_units": rise, "air_before": float(launch["air"]),
            "air_at_surface": float(surface["air"]), "surface_tick": int(surface["tick"]),
            "release_tick": int(rows[swim_end]["tick"]), "lives": int(surface["lives"])}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("campaign", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(audit(args.campaign), indent=2))
    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f"Dragonfly swim: {error}\n")
