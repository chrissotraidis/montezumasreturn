#!/usr/bin/env python3
"""Revisit the original Temple treasure chamber from a verified normal campaign input trace."""
import argparse
import csv
import json
from pathlib import Path

from audit_profile import inspect, read_profile
from fixtures.temple_complete import verify as verify_campaign
from fixtures.temple_treasure_room import TreasureRoom
from verify_native_feedback import ROOT, run_feedback
from verify_native_profile import PLAYER


def verify(output):
    verify_campaign(output)
    with (output / "campaign.csv").open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    chamber = [r for r in rows if r["room"] == "TREASURE" and r["level"] == "t1"]
    finish = rows[-1]
    if (not chamber or (chamber[0]["treasure"], chamber[0]["score"]) != ("7", "11700")
            or (chamber[-1]["treasure"], chamber[-1]["score"]) != ("22", "20700")
            or (finish["room"], finish["state"], finish["exit_flag"], finish["lives"]) != ("SEEYA", "4", "1", "2")):
        raise ValueError("missing the fifteen original treasure pickups or normal authored exit")
    stage = inspect(read_profile(output / "profile" / PLAYER))["stages"][0]
    if stage["best_score"] != 28700:
        raise ValueError("the original profile did not persist the earned result")
    return dict(treasure=22, total=84, stage_points=20700, best_score=stage["best_score"],
                health=float(finish["health"]), hats=2, exit_tick=int(finish["tick"]))


def run(reference, output, host):
    verify_campaign(reference)
    with (reference / "keys.csv").open(newline="") as stream:
        changes = {int(r["sequence"]): r["held_for_next_tick"] for r in csv.DictReader(stream)}
    chamber = TreasureRoom()
    held = ()

    def control(frame):
        nonlocal held
        row = frame.campaign
        if chamber.started is not None or (row and row["level"] == "t1" and row["room"] == "TREASURE"):
            # Release the controller during the final fall. The original then
            # processes the exit, results and profile write without more keys.
            if row["room"] == "SEEYA" and float(row["player_y"]) < -54:
                return None
            return chamber.control(frame)
        if frame.sequence in changes:
            value = changes[frame.sequence]
            held = None if value == "stop" else tuple(filter(None, value.split(":")))
        return held

    run_feedback(output, control, host=host, seconds=240, entity_ids="PLAYER", clock_step=8,
                 menu=(reference / "menu.keys").read_text(), frame_every=600)
    return verify(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path, help="verified native normal Temple run with keys and profile")
    parser.add_argument("output", type=Path, help="fresh private directory under build")
    parser.add_argument("--host", type=Path, default=ROOT / "build/native/host")
    args = parser.parse_args()
    print(json.dumps(run(args.reference, args.output, args.host.resolve()), indent=2))
