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
    collections = {"pearls": ("39000", "36"), "arc": ("40500", "40"), "dome": ("44000", "45"),
                   "perfect": ("54500", "60")}
    if mode in collections:
        score, treasure = collections[mode]
        if mode in ("dome", "perfect") and "collected all four DOME pearls" not in log.read_text():
            raise ValueError("missing the four-pearl DOME checkpoint")
        endpoint = tuple(end[key] for key in ("room", "state", "score", "treasure", "lives", "deaths"))
        if endpoint != ("WATEND", "4", score, treasure, "1", "2") or rooms[0] != "WENTER":
            raise ValueError(f"expected the {treasure}-pearl route from WENTER to the normal Dragonfly exit")
        if "collected the WRITE pearl stack" not in log.read_text():
            raise ValueError("missing the eleven-pearl WRITE checkpoint")
        return dict(scope="host", inputs=len(rows)-1, endpoint=end["room"], treasure=int(end["treasure"]),
                    score=int(end["score"]), lives=int(end["lives"]), deaths=int(end["deaths"]))
    if mode == "swarm":
        if rooms != ["DROPITX", "BMIKESX", "DROPITX", "BMIKESX", "WATENDX"] or end["state"] != "4" or end["score"] != "2500":
            raise ValueError("expected the alternate boss layout to finish")
        if "fixture finished after " not in log.read_text():
            raise ValueError("WATERX nine-enemy verifier did not finish")
        return dict(scope="host", ticks=len(rows), rooms=rooms, endpoint=end["room"],
                    state=int(end["state"]), score=int(end["score"]), lives=int(end["lives"]))
    west = ("WENTER HICHAIR DRAIN ARCH BREATH DOME ZING DOME TOWRITE WRITE "
            "TOWRITE DOME BREATH ARCH DRAIN HICHAIR WENTER HICHAIR TSQUARE "
            "STREAMER L SHSWING TOKEY2 NICKPIT TOKEY2 SHSWING L STREAMER TSQUARE").split()
    if rooms[:len(west)] != west:
        raise ValueError("missing the normal approach, both disc sockets or the west key circuit")
    arena = mode in ("arena", "finish")
    if arena:
        east = ("DIVE PLUNGE PLDOWN PL2DOWN PL2UP PLUP GUN JOINT NJ TOKEY1 STATUES "
                "TOKEY1 NJ JOINT CIRCA SNICK VENT BELLE DELUXE TSQUARE DIVE DROPIN DROPIT BMIKES").split()
        if mode == "finish":
            east.append("WATEND")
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
    expected = {"west": ("TSQUARE", "3", "6500", "2", "1"),
                "arena": ("BMIKES", "3", "25000", "1", "2"),
                "finish": ("WATEND", "4", "32500", "1", "2")}[mode]
    if tuple(end[k] for k in ("room", "state", "score", "lives", "deaths")) != expected:
        raise ValueError("unexpected normal route endpoint")
    return dict(scope="host", ticks=len(rows), rooms=rooms, endpoint=end["room"],
                state=int(end["state"]), score=int(end["score"]), lives=int(end["lives"]), health=float(end["health"]),
                discs=stock["e9944b4c"], keys=keys)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("west", "arena", "finish", "swarm", "pearls", "arc", "dome", "perfect"))
    parser.add_argument("trace", type=Path)
    parser.add_argument("log", type=Path)
    print(json.dumps(verify(**vars(parser.parse_args())), indent=2))
