#!/usr/bin/env python3
"""Replay the original side-loop controls, jump for the JAMES handle, and check its eleven pickups."""
import argparse
import csv
from pathlib import Path

from verify_native_feedback import ROOT, run_feedback


def check_pickups(trace, start, initial_treasure, initial_score):
    collected = 0
    with trace.open(newline="") as stream:
        for row in csv.DictReader(stream):
            if int(row["tick"]) < start:
                continue
            count = int(row["treasure"]) - initial_treasure
            if count == collected:
                continue
            if (count != collected + 1 or row["room"] != "JAMES" or row["locomotion"] != "5" or
                    int(row["score"]) != initial_score + 750 * count):
                raise ValueError(f"unexpected moving-handle pickup at tick {row['tick']}")
            collected = count
    if collected != 11:
        raise ValueError(f"expected eleven moving-handle pearls, found {collected}")


def verify(reference, output, host):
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
        if start is None and row and row["room"] == "TOJAMES" and float(row["player_z"]) >= -196.74:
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
    if (not attached or final["room"] != "JAMES" or int(final["score"]) != initial_score + 8250 or
            final["treasure_total"] != "84" or final["replay"] != "0" or final["campaign_enabled"] != "1"):
        raise ValueError("original JAMES result does not match the eleven handle pearls")
    check_pickups(output / "campaign.csv", start, initial_treasure, initial_score)
    return frame


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--host", type=Path, default=ROOT / "build/native/host")
    args = parser.parse_args()
    frame = verify(args.reference, args.output, args.host)
    print(f"All eleven JAMES pearls collected on the handle at native tick {frame.tick}")
