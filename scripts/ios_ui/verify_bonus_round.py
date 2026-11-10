#!/usr/bin/env python3
"""Verify the original Temple bonus countdown through its timeout."""

import argparse
import csv
import json
import math
from pathlib import Path


def audit(path):
    with path.open(newline="") as trace:
        rows = list(csv.DictReader(trace))
    if not rows:
        raise ValueError("missing original gameplay ticks")
    timer = [float(row["timer"]) for row in rows]
    if any(row["level"] != "bonus1" or row["room"] != "BOUNCE" or
           row["campaign_index"] != "0" or row["campaign_enabled"] != "1" or
           row["level_mode"] != "2" or row["replay"] != "0" or row["exit_flag"] != "0" or
           int(row["tick"]) != tick for tick, row in enumerate(rows, 1)):
        raise ValueError("expected consecutive ticks of the live Temple campaign bonus")
    if (not 59.8 <= timer[0] <= 60 or timer[-1] != 0 or
            not all(math.isfinite(value) and value > 0 for value in timer[:-1]) or
            any(after > before for before, after in zip(timer, timer[1:]))):
        raise ValueError("the original timer did not count down from 60 seconds to zero")
    if (any(row["state"] != "3" for row in rows[:-1]) or rows[-1]["state"] != "6" or
            int(rows[-1]["lives"]) <= 0 or
            int(rows[-1]["treasure"]) >= int(rows[-1]["treasure_total"])):
        raise ValueError("the bonus did not reach its original timeout results with lives remaining")

    return {"level": "bonus1", "room": "BOUNCE", "timeout_tick": len(rows),
            "initial_timer": timer[0], "last_live_timer": timer[-2],
            "wall_seconds": (int(rows[-1]["elapsed_ms"]) - int(rows[0]["elapsed_ms"])) / 1000,
            "lives_at_timeout": int(rows[-1]["lives"]),
            "treasures_at_timeout": int(rows[-1]["treasure"]),
            "treasures_total": int(rows[-1]["treasure_total"])}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("campaign", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(audit(args.campaign), indent=2))
    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f"Bonus round: {error}\n")
