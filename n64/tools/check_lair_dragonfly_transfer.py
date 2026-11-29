"""Check the earned Lair boss and fourth campaign map against host states and retail art."""
import argparse
import csv
import json
from pathlib import Path
import re

from PIL import Image, ImageChops, ImageStat


def check(trace, log, art, source="un"):
    if source == "un":
        count, skip, score = 38092, 37000, 14200
        start, exit_room, entry = "ASTARTT", "UNDONE", "WENTER"
        short, title, target, directory = "Lair", "Lair of the Lavalord", "Dragonfly", "water"
        success = "ok earned Lair map to playable Dragonfly"
        emblem = (184, 98, 216, 130)
    elif source == "water":
        count, skip, score = 46729, 43000, 30000
        start, exit_room, entry = "WENTER", "WATEND", "INAPE"
        short, title, target, directory = "Dragonfly", "Dragonfly Dungeon", "Monkey", "platter"
        success = "ok earned Dragonfly map to playable Monkey"
        emblem = (82, 146, 114, 178)
    elif source == "platter":
        count, skip, score = 44800, 43000, 12600
        start, exit_room, entry = "INAPE", "GONER", "FIVEJUMP"
        short, title, target, directory = "Monkey", "Monkey Madness", "Circus", "flingy"
        success = "ok earned Monkey map to playable Circus"
        emblem = (123, 146, 155, 178)
    elif source == "flingy":
        count, skip, score = 40218, 36670, 13500
        start, exit_room, entry = "FIVEJUMP", "ENDIT", "INCOME"
        short, title, target, directory = "Circus", "Aztec Circus", "Spikes", "t2"
        success = "ok earned Circus map to playable Spikes"
        emblem = (164, 146, 196, 178)
    elif source == "t2":
        count, skip, score = 34835, 32835, 16500
        start, exit_room, entry = "INCOME", "T2DOWN", "WELCOME"
        short, title, target, directory = "Spikes", "Spikes 'n' Skulls", "Rat", "christ"
        success = "ok earned Spikes map to playable Rat"
        emblem = (205, 146, 237, 178)
    elif source == "christ":
        count, skip, score = 27131, 24832, 11800
        start, exit_room, entry = "WELCOME", "RATEND", "DROPIN"
        short, title, target, directory = "Rat", "Rat Race", "Halls", "wood"
        success = "ok earned Rat map to playable Halls"
        emblem = (144, 191, 176, 223)
    else:
        raise ValueError(f"Unknown stage {source}")
    with trace.open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    if (len(rows) != count+1 or rows[0]["room"] != start or int(rows[skip]["score"]) != score
            or rows[-1]["room"] != exit_room or rows[-1]["state"] != "4"):
        raise ValueError(f"Incomplete normal {short} route")
    data = log.read_text()
    ordered = ("campaign entered rom:/t1/", f"title restored rom:/{source}/", f"handoff image {short}-results",
               f"handoff image {target}-map", f"earned {title} map", f"rom:/{source}/ retired",
               f"campaign entered rom:/{directory}/ room={entry}", f"handoff image {target}-entry",
               f"handoff image {target}-pause", "menu pak saving=1 result=0 generation=1",
               "menu pak saving=0 result=0 generation=1", "DONE " + success)
    offset = 0
    for marker in ordered:
        at = data.find(marker, offset)
        if at < 0:
            raise ValueError(f"Missing or unordered {marker}")
        offset = at + len(marker)
    samples = re.findall(rf"^MR64 {short} tail (\d+) (.+)$", data, re.MULTILINE)
    if len(samples) != count-skip:
        raise ValueError(f"Found {len(samples)} {short} samples")
    fields = ("room", "player_x", "player_y", "player_z", "yaw", "stage_seconds", "score", "treasure", "lives")
    for i, ((number, payload), row) in enumerate(zip(samples, rows[skip+1:])):
        if int(number) != i or payload.split() != [row[key] for key in fields]:
            raise ValueError(f"{short} input {i}: {payload} vs {[row[key] for key in fields]}")
    frames = dict(re.findall(r"handoff image ([\w-]+) frame=(\d+)", data))

    def region(file, bounds):
        with Image.open(file) as image:
            return image.convert("RGB").crop(bounds)

    def capture(name):
        return log.parent / f"frame-{frames[name]}.png"

    box = emblem
    diff = ImageChops.difference(region(capture(f"{target}-map"), box), region(art/f"campaign-map-{target.lower()}.png", box))
    if max(ImageStat.Stat(diff).mean) > 4:
        raise ValueError("Unlocked map emblem differs from original artwork")
    if region(capture(f"{target}-pause"), (45, 57, 109, 121)).tobytes() != region(art/f"{target.lower()}.png", (8, 8, 72, 72)).tobytes():
        raise ValueError("Pause portrait differs from the retail emblem")
    return {f"{short.lower()}_samples": len(samples), f"{short.lower()}_exit": exit_room, "score": int(rows[-1]["score"]),
            "entered": entry, "captures": frames}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("trace", "log", "art"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--source", choices=("un","water","platter","flingy","t2","christ"), default="un")
    args = parser.parse_args()
    print(json.dumps(check(args.trace, args.log, args.art, args.source), indent=2))
