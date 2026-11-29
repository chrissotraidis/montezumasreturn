#!/usr/bin/env python3
"""Replay the original side-loop controls, jump for the JAMES handle, and check its eleven pickups."""
import argparse
import csv
import math
from pathlib import Path

from verify_native_feedback import ROOT, run_feedback
from fixtures.temple_entrance_treasure import steer


def check_pickups(trace, start, initial_treasure, initial_score, room, expected, points):
    collected = 0
    with trace.open(newline="") as stream:
        for row in csv.DictReader(stream):
            if int(row["tick"]) < start:
                continue
            count = int(row["treasure"]) - initial_treasure
            if count == collected:
                continue
            if (count != collected + 1 or row["room"] != room or row["locomotion"] != "5" or
                    int(row["score"]) != initial_score + points * count):
                raise ValueError(f"unexpected moving-handle pickup at tick {row['tick']}")
            collected = count
    if collected != expected:
        raise ValueError(f"expected {expected} pickups in {room}, found {collected}")


def verify(reference, output, host, rising_lift=False):
    with (reference / "keys.csv").open(newline="") as stream:
        changes = {int(row["sequence"]): tuple(filter(None, row["held_for_next_tick"].split(":")))
                   for row in csv.DictReader(stream)}
    held = ()
    start = None
    initial_treasure = initial_score = 0
    attached = False
    def drive(frame):
        nonlocal held, start, initial_treasure, initial_score, attached
        row = frame.campaign
        if rising_lift and row and row["room"] == "UPWEGO" and row["locomotion"] == "5":
            if start is None:
                start = frame.tick
                initial_treasure, initial_score = int(row["treasure"]), int(row["score"])
            attached = True
            if int(row["treasure"]) == initial_treasure + 3:
                return None
            if float(row["player_y"]) > -5:
                raise ValueError("passed the final UPWEGO gem")
            # The original reports the reverse heading while Max hangs on this bar.
            facing = dict(row, yaw=float(row["yaw"]) + math.pi)
            return steer(facing, frame.entities["PLAYER"][0], -8.96, -121.46)
        if rising_lift and attached:
            raise ValueError("released the rising bar before collecting all three gems")
        if not rising_lift and start is None and row and row["room"] == "TOJAMES" and float(row["player_z"]) >= -196.74:
            start = frame.tick
            initial_treasure, initial_score = int(row["treasure"]), int(row["score"])
        if start is not None:
            elapsed = frame.tick - start
            if row["locomotion"] == "5":
                attached = True
                return None if int(row["treasure"]) == initial_treasure + 11 else ()
            if elapsed > 180 or attached:
                raise ValueError("original player missed or released the JAMES handle")
            return ("up", "ctrl") if 18 <= elapsed < 36 else ("up",)
        held = changes.get(frame.sequence, held)
        if "stop" in held:
            raise ValueError("side-loop recording ended before the takeoff")
        return held

    frame = run_feedback(output, drive, host=host, seconds=290, clock_step=8, entity_ids="PLAYER",
                         frame_every=1000000, menu=(reference / "menu.keys").read_text(), close_on_stop=True)
    final = frame.campaign
    room, expected, points = ("UPWEGO", 3, 1000) if rising_lift else ("JAMES", 11, 750)
    if (not attached or final["room"] != room or int(final["score"]) != initial_score + expected * points or
            final["treasure_total"] != "84" or final["replay"] != "0" or final["campaign_enabled"] != "1"):
        raise ValueError("original result does not match the moving-bar pickups")
    check_pickups(output / "campaign.csv", start, initial_treasure, initial_score, room, expected, points)
    return frame


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--host", type=Path, default=ROOT / "build/native/host")
    parser.add_argument("--rising-lift", action="store_true", help="collect the three UPWEGO gems on the rising bar")
    args = parser.parse_args()
    frame = verify(args.reference, args.output, args.host, args.rising_lift)
    print(f"Verified moving-bar pickups in {frame.campaign['room']} at native tick {frame.tick}")
