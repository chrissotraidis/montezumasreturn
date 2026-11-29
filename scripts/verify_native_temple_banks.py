#!/usr/bin/env python3
"""Verify original Temple entrance and bridge pickups with ordinary controls."""
import argparse
import csv
import math
from pathlib import Path

from fixtures.temple_entrance_treasure import steer
from verify_native_feedback import ROOT, TEMPLE_MENU, run_feedback


def verify(reference, output, host, bridge=False, opening=None):
    if reference is not None:
        with (reference / "keys.csv").open(newline="") as stream:
            changes = {int(row["sequence"]): tuple(filter(None, row["held_for_next_tick"].split(":")))
                       for row in csv.DictReader(stream)}
        menu = (reference / "menu.keys").read_text()
    else:
        menu = TEMPLE_MENU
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

    room, trigger_z, seconds = "ENTERT", 50.6, 180
    jumps = {10, 12}
    jump_start, jump_end, tolerance = 4, 28, .17
    if bridge:
        room, trigger_z, seconds = "BRIDGE", -87, 295
        # Each crossbeam runs beneath the center rail. Jump back onto the rail
        # after collecting the pearl at each end.
        path = tuple((x, z) for z in (-91.437, -107.458)
                     for x in (-55.72, -57.72, -55.72, -53.72, -55.72))
        awards = (500,) * 4
        jumps = {2, 4, 7, 9}
        jump_start, jump_end, tolerance = 2, 21, .2

    def drive(frame):
        nonlocal held, index, start, initial, score, collected
        row = frame.campaign
        if index is None:
            if not row or row["room"] != room or float(row["player_z"]) >= trigger_z:
                if opening is not None:
                    return opening.control(frame) if row and row["state"] == "3" else ()
                held = changes.get(frame.sequence, held)
                if "stop" in held:
                    raise ValueError(f"recording ended before {room}")
                return held
            index, start = 0, frame.tick
            initial, score = int(row["treasure"]), int(row["score"])
        count = int(row["treasure"]) - initial
        if (row["room"] != room or row["treasure_total"] != "84" or
                row["campaign_enabled"] != "1" or row["replay"] != "0" or
                not collected <= count <= min(collected + 1, len(awards)) or
                int(row["score"]) != score + sum(awards[:count])):
            raise ValueError(f"unexpected native pickup at tick {frame.tick}")
        collected = count
        if collected == len(awards):
            return None
        elapsed = frame.tick - start
        if index >= len(path) or elapsed > (420 if bridge else 350):
            raise ValueError(f"missed {room} waypoint {index} with {collected} pickups")
        x, z = path[index]
        keys = steer(row, frame.entities["PLAYER"][0], x, z)
        if index in jumps and jump_start < elapsed < jump_end:
            keys.append("ctrl")
        distance = math.hypot(x - float(row["player_x"]), z - float(row["player_z"]))
        settled = elapsed > (47 if bridge and index in jumps else 22)
        if distance < tolerance and settled and (bridge or index != 1 or collected):
            index += 1
            start = frame.tick
        return keys

    frame = run_feedback(output, drive, host=host, seconds=300 if opening else seconds, clock_step=8,
                         entity_ids="PLAYER,EAGLEX1,EAGLEX2" if opening else "PLAYER",
                         frame_every=1000000, menu=menu, close_on_stop=True)
    if collected != len(awards):
        raise ValueError(f"native run ended after {collected}/{len(awards)} pickups in {room}")
    return frame


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--host", type=Path, default=ROOT / "build/native/host")
    parser.add_argument("--bridge", action="store_true", help="collect all four pearls on the two crossbeams")
    args = parser.parse_args()
    result = verify(args.reference, args.output, args.host, args.bridge)
    print(f"Verified pickups in {result.campaign['room']} at native tick {result.tick}")
