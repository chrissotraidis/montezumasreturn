#!/usr/bin/env python3
"""Check the Whiz pivot gem or the drum rim against the original Temple engine."""
import argparse
import csv
import math
from pathlib import Path

from fixtures.temple_entrance_treasure import steer
from verify_native_feedback import ROOT, run_feedback


def verify(reference, output, host, route):
    with (reference / "keys.csv").open(newline="") as stream:
        changes = {int(row["sequence"]): tuple(filter(None, row["held_for_next_tick"].split(":")))
                   for row in csv.DictReader(stream)}
    drum = route == "drum"
    room = "DRUM" if drum else "JEFFER"
    expected = 13 if drum else 1
    rim = ((-93.88, -112.32), (-93.88, -119.55))
    pivot_x, pivot_z = -39.8648, -126.809
    held = ()
    initial = start = jump = None
    score = point = 0

    def drive(frame):
        nonlocal held, initial, start, jump, score, point
        row = frame.campaign
        if row and row["room"] == room:
            x, y, z = (float(row["player_" + axis]) for axis in "xyz")
            landed = x < -93.25 and y < -37.2 if drum else y > -34.9 and x < -34.15 and z < -127.4
            if initial is None and (drum or landed):
                initial, score = int(row["treasure"]), int(row["score"])
            if start is None and landed:
                start = frame.tick
        if start is None:
            held = changes.get(frame.sequence, held)
            if "stop" in held:
                raise ValueError(f"reference ended before landing in {room}")
            return held
        if row["room"] != room or row["campaign_enabled"] != "1" or row["replay"] != "0":
            raise ValueError(f"left normal {room} before completing the route")
        if int(row["treasure"]) == initial + expected:
            return None
        if drum:
            if point >= len(rim) or frame.tick - start > 300 or y < -38.1:
                raise ValueError("missed drum rim or its pearls")
            tx, tz = rim[point]
            keys = steer(row, frame.entities["PLAYER"][0], tx, tz)
            if math.hypot(x - tx, z - tz) < .18:
                point += 1
                start = frame.tick
            return keys
        if y < -36 or frame.tick - start > 180:
            raise ValueError("missed the Whiz pivot")
        if jump is None and math.hypot(x - pivot_x, z - pivot_z) < 2.6:
            jump = frame.tick
        keys = steer(row, frame.entities["PLAYER"][0], pivot_x, pivot_z)
        if jump is not None and frame.tick - jump < 20:
            keys.append("ctrl")
        return keys

    frame = run_feedback(output, drive, host=host, seconds=300, clock_step=8, entity_ids="PLAYER",
                         frame_every=1000000, menu=(reference / "menu.keys").read_text(), close_on_stop=True)
    awards = ([500, 500, 1000] + [500] * 10) if drum else [500]
    with (output / "campaign.csv").open(newline="") as stream:
        rows = csv.DictReader(stream)
        prev = next(rows)
        gains = []
        for row in rows:
            if row["room"] == room and int(row["treasure"]) > int(prev["treasure"]):
                if int(row["treasure"]) != int(prev["treasure"]) + 1:
                    raise ValueError("unexpected treasure counter increment")
                gains.append(int(row["score"]) - int(prev["score"]))
            prev = row
    if (gains != awards or frame.campaign["treasure_total"] != "84" or
            int(frame.campaign["score"]) != score + sum(awards)):
        raise ValueError(f"unexpected {room} pickup awards {gains}")
    return frame


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("route", choices=("drum", "whiz"))
    parser.add_argument("reference", type=Path, help="ordinary native Temple finish with keys.csv and menu.keys")
    parser.add_argument("output", type=Path)
    parser.add_argument("--host", type=Path, default=ROOT / "build/native/host")
    args = parser.parse_args()
    frame = verify(args.reference, args.output, args.host, args.route)
    print(f"Verified {args.route} at tick {frame.tick}, {frame.campaign['treasure']}/84, {frame.campaign['score']} points")
