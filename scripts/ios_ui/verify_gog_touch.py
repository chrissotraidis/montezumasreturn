#!/usr/bin/env python3
"""Verify that the normal iPhone app's touch attack actually damaged Gog."""

import argparse
import csv
import json
import math
from pathlib import Path
import re


def read_trace(directory, name):
    with (directory / name).open(newline="") as file:
        return list(csv.DictReader(file))


def audit(directory):
    campaign = {int(row["tick"]): row for row in read_trace(directory, "campaign.csv")}
    actors = [row for row in read_trace(directory, "entities.csv")
              if row["id"] == "GOG" and row["active"] == "1" and row["health"]]
    if not actors or len({row["object"] for row in actors}) != 1 or float(actors[0]["health"]) != 10:
        raise ValueError("expected the original Gog actor starting at full health")
    if not all(row["level"] == "t1x" and row["room"] == "PLACEX" and row["state"] == "3"
               and row["replay"] == "0" and row["campaign_enabled"] == "0"
               for row in campaign.values()):
        raise ValueError("expected live gameplay in the original alternate Temple arena")
    log = (directory / "stderr.log").read_text(errors="replace")
    contacts = [(float(x), float(y)) for x, y in re.findall(
        r"SDL_EVENT_FINGER_DOWN \([^\n]*?\bx=([\d.]+) y=([\d.]+)", log)]
    for x, scan in ((.132, 224), (.883, 44)):
        if not any(abs(px - x) < .02 and abs(py - .746) < .02 for px, py in contacts):
            raise ValueError("missing a native Jump or Kick finger contact")
        if f"[controls] key {scan} down" not in log or f"[controls] key {scan} up" not in log:
            raise ValueError("missing a touch-generated SDL key press or release")

    damage = []
    for before, after in zip(actors, actors[1:]):
        hp_before, hp_after = float(before["health"]), float(after["health"])
        if hp_after >= hp_before:
            continue
        tick = int(after["tick"])
        frame = campaign[tick]
        height = float(frame["player_y"])
        distance = math.hypot(*(float(after[axis]) - float(frame[f"player_{axis}"]) for axis in "xz"))
        active = set(frame["active_scans"].split(":"))
        if ({"1d", "39"} <= active and frame["combat_phase"] != "0"
                and frame["combat_type"] == "2" and distance < 1.85 and height > -35):
            damage.append({"tick": tick, "stage_seconds": float(frame["stage_seconds"]),
                           "gog_health_before": hp_before, "gog_health_after": hp_after,
                           "distance_at_impact": distance, "player_height": height,
                           "player_lives": int(frame["lives"])})
    if not damage:
        raise ValueError("no damage during an airborne attack with the original Jump and Kick held")
    return {"verified_air_kick_hits": damage, "gog_final_health": float(actors[-1]["health"])}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="directory with campaign.csv, entities.csv, and stderr.log")
    args = parser.parse_args()
    try:
        print(json.dumps(audit(args.directory), indent=2))
    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f"Gog touch fight: {error}\n")
