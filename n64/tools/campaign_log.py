#!/usr/bin/env python3
"""Extract N4 ROM campaign and actor-health CSVs from an ares ISViewer log."""
import argparse
import csv
from pathlib import Path

FIELDS = ("tick", "player_x", "player_y", "player_z", "yaw", "pitch", "room",
          "score", "state", "checkpoint", "health", "treasure", "stage_seconds", "lives", "deaths")


def extract(log, campaign, entities):
    count = 0
    with log.open() as source, campaign.open("w", newline="") as cf, entities.open("w", newline="") as ef:
        rows, actors = csv.writer(cf), csv.writer(ef)
        rows.writerow(FIELDS)
        actors.writerow(("tick", "id", "health"))
        for line in source:
            if line.startswith("MR64C "):
                values = line.split()[1:]
                if len(values) == len(FIELDS) - 2:
                    values += ["", ""]  # old logs did not prove life/death state
                if len(values) != len(FIELDS):
                    raise ValueError(f"invalid campaign row: {line.strip()}")
                rows.writerow(values)
                count += 1
            elif line.startswith("MR64E "):
                values = line.split()[1:]
                if len(values) != 3:
                    raise ValueError(f"invalid actor row: {line.strip()}")
                actors.writerow(values)
    if not count:
        raise ValueError("no campaign rows in log")
    return count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    parser.add_argument("campaign", type=Path)
    parser.add_argument("entities", type=Path)
    args = parser.parse_args()
    print(f"extracted {extract(args.log, args.campaign, args.entities)} campaign rows")


if __name__ == "__main__":
    main()
