#!/usr/bin/env python3
"""Collect both lower gems and six upper pearls in the original Temple entrance."""
import argparse
import csv
import math
from pathlib import Path

from fixtures.temple_entrance_treasure import steer
from verify_native_feedback import ROOT, run_feedback


def verify(reference, output, host):
    with (reference / "keys.csv").open(newline="") as stream:
        changes = {int(row["sequence"]): tuple(filter(None, row["held_for_next_tick"].split(":")))
                   for row in csv.DictReader(stream)}
    # Cross the west and east banks, then jump the two steps to the high row.
    path = ((-55.7, 49.6), (-60.1, 49.8), (-60.1, 44), (-60.1, 37),
            (-55.5, 37), (-51, 37), (-50.6, 49.85), (-50.6, 40), (-54.8, 37),
            (-55.8, 35.9), (-55.1, 32.3), (-55.9, 32.3), (-55.9, 29.1),
            (-56.4, 29.1), (-55.8, 29.1), (-55.25, 29.1), (-54.7, 29.1),
            (-54.2, 29.1), (-53.7, 29.1))
    held = ()
    index = None
    start = initial = score = collected = 0
    awards = (1000, 1000, 500, 500, 500, 500, 500, 500)

    def drive(frame):
        nonlocal held, index, start, initial, score, collected
        row = frame.campaign
        if index is None:
            if not row or row["room"] != "ENTERT" or float(row["player_z"]) >= 50.6:
                held = changes.get(frame.sequence, held)
                if "stop" in held:
                    raise ValueError("recording ended before ENTERT")
                return held
            index, start = 0, frame.tick
            initial, score = int(row["treasure"]), int(row["score"])
        count = int(row["treasure"]) - initial
        if (row["room"] != "ENTERT" or row["treasure_total"] != "84" or
                row["campaign_enabled"] != "1" or row["replay"] != "0" or
                not collected <= count <= min(collected + 1, len(awards)) or
                int(row["score"]) != score + sum(awards[:count])):
            raise ValueError(f"unexpected native pickup at tick {frame.tick}")
        collected = count
        if collected == len(awards):
            return None
        elapsed = frame.tick - start
        if index >= len(path) or elapsed > 350:
            raise ValueError(f"missed ENTERT waypoint {index} with {collected} pickups")
        x, z = path[index]
        keys = steer(row, frame.entities["PLAYER"][0], x, z)
        if index in (10, 12) and 4 < elapsed < 28:
            keys.append("ctrl")
        distance = math.hypot(x - float(row["player_x"]), z - float(row["player_z"]))
        if distance < .17 and elapsed > 22 and (index != 1 or collected):
            index += 1
            start = frame.tick
        return keys

    frame = run_feedback(output, drive, host=host, seconds=180, clock_step=8, entity_ids="PLAYER",
                         frame_every=1000000, menu=(reference / "menu.keys").read_text(), close_on_stop=True)
    if collected != len(awards):
        raise ValueError("native run ended before the eighth pickup")
    return frame


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--host", type=Path, default=ROOT / "build/native/host")
    args = parser.parse_args()
    result = verify(args.reference, args.output, args.host)
    print(f"Verified eight ENTERT pickups at native tick {result.tick}")
