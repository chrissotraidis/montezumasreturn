#!/usr/bin/env python3
"""Verify both opening gems and both Temple staircases through the original eye gate."""
import argparse
import csv
from pathlib import Path

from fixtures.temple_entrance_treasure import EntranceTreasure
from verify_native_feedback import ROOT, run_feedback


def verify(output, host):
    route = EntranceTreasure()
    def control(frame):
        row = frame.campaign
        if not row or row["state"] != "3":
            return ()
        if row["room"] == "FLEX":
            return None
        return route.control(frame)
    result = run_feedback(output, control, host=host, seconds=100, clock_step=8, entity_ids="PLAYER",
                          frame_every=100000, close_on_stop=True)
    with (output / "campaign.csv").open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    if not rows or rows[0]["room"] != "CANNY" or rows[0]["treasure"] != "0":
        raise ValueError("expected a fresh Temple opening")
    pickups = [after["room"] for before, after in zip(rows, rows[1:])
               if int(after["treasure"]) == int(before["treasure"]) + 1]
    final = result.campaign
    if (pickups != ["CANNY", "NGCAVE", *(["ENTER"] * 6)] or final["room"] != "FLEX" or
            any(final[key] != value for key, value in dict(campaign_enabled="1", campaign_index="0",
                    level_mode="0", replay="0", treasure="8", treasure_total="84", score="5200", lives="3").items())):
        raise ValueError("expected the eight pickups and two pressure buttons before FLEX")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--host", type=Path, default=ROOT / "build/native/host")
    args = parser.parse_args()
    frame = verify(args.output, args.host)
    print(f"Collected eight treasures and crossed the eye gate at native tick {frame.tick}")
