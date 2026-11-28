"""Verify the earned WATER route from host state and inventory telemetry."""
import argparse
import csv
import itertools
import json
from pathlib import Path


def verify(mode, trace, log):
    with trace.open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    end = rows[-1]
    rooms = [room for room, _ in itertools.groupby(r["room"] for r in rows)]
    west = ("WENTER HICHAIR DRAIN ARCH BREATH DOME ZING DOME TOWRITE WRITE "
            "TOWRITE DOME BREATH ARCH DRAIN HICHAIR WENTER HICHAIR TSQUARE "
            "STREAMER L SHSWING TOKEY2 NICKPIT TOKEY2 SHSWING L STREAMER TSQUARE").split()
    if rooms[:len(west)] != west:
        raise ValueError("missing the normal approach, both disc sockets or the west key circuit")
    arena = mode == "arena"
    if arena:
        east = ("DIVE PLUNGE PLDOWN PL2DOWN PL2UP PLUP GUN JOINT NJ TOKEY1 STATUES "
                "TOKEY1 NJ JOINT CIRCA SNICK VENT BELLE DELUXE TSQUARE DIVE DROPIN DROPIT BMIKES").split()
        if rooms[len(west):] != east:
            raise ValueError("missing part of the east key route to the normal boss arena")
    elif rooms != west:
        raise ValueError("expected to stop at the west TSQUARE shelf")
    stock = {"e9944b4c": [], "b5701fe0": []}  # original IDs DISC and OCTKEY
    completed = False
    with log.open() as stream:
        for line in stream:
            if line.startswith("fixture finished after "):
                completed = True
            if line.startswith("MR64I "):
                _, _, item, value = line.split()
                if item in stock and stock[item][-1:] != [int(value)]:
                    stock[item].append(int(value))
    if not completed or stock["e9944b4c"] != [0, 1, 2, 1, 0]:
        raise ValueError("expected a finished fixture with both discs collected and seated")
    keys = [0, 1, 2, 1, 0] if arena else [0, 1]
    if stock["b5701fe0"] != keys:
        raise ValueError("unexpected octopus key inventory sequence")
    expected = ("BMIKES", "25000", "1", "2") if arena else ("TSQUARE", "6500", "2", "1")
    if tuple(end[k] for k in ("room", "score", "lives", "deaths")) != expected:
        raise ValueError("unexpected normal route endpoint")
    return dict(scope="host", ticks=len(rows), rooms=rooms, endpoint=end["room"],
                score=int(end["score"]), lives=int(end["lives"]), health=float(end["health"]),
                discs=stock["e9944b4c"], keys=keys)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("west", "arena"))
    parser.add_argument("trace", type=Path)
    parser.add_argument("log", type=Path)
    print(json.dumps(verify(**vars(parser.parse_args())), indent=2))
