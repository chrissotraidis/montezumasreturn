"""Check the earned Lair boss and fourth campaign map against host states and retail art."""
import argparse
import csv
import json
from pathlib import Path
import re

from PIL import Image, ImageChops, ImageStat


def check(trace, log, art):
    with trace.open(newline="") as source:
        rows = list(csv.DictReader(source))
    if len(rows) != 38093 or rows[0]["room"] != "ASTARTT" or rows[37000]["score"] != "14200":
        raise ValueError("Incomplete normal Lair route")
    data = log.read_text()
    ordered = ("campaign entered rom:/t1/", "title restored rom:/un/", "handoff image Lair-results",
               "handoff image Dragonfly-map", "earned Lair of the Lavalord map", "rom:/un/ retired",
               "campaign entered rom:/water/ room=WENTER", "handoff image Dragonfly-entry",
               "handoff image Dragonfly-pause", "menu pak saving=1 result=0 generation=1",
               "menu pak saving=0 result=0 generation=1", "DONE ok earned Lair map to playable Dragonfly")
    offset = 0
    for marker in ordered:
        at = data.find(marker, offset)
        if at < 0:
            raise ValueError(f"Missing or unordered {marker}")
        offset = at + len(marker)
    samples = re.findall(r"^MR64 Lair tail (\d+) (.+)$", data, re.MULTILINE)
    if len(samples) != 1092:
        raise ValueError(f"Found {len(samples)} Lair samples")
    fields = ("room", "player_x", "player_y", "player_z", "yaw", "stage_seconds", "score", "treasure", "lives")
    for i, ((number, payload), row) in enumerate(zip(samples, rows[37001:])):
        if int(number) != i or payload.split() != [row[key] for key in fields]:
            raise ValueError(f"Lair input {i}: {payload} vs {[row[key] for key in fields]}")
    frames = dict(re.findall(r"handoff image ([\w-]+) frame=(\d+)", data))

    def region(file, bounds):
        with Image.open(file) as image:
            return image.convert("RGB").crop(bounds)

    def capture(name):
        return log.parent / f"frame-{frames[name]}.png"

    box = (184, 98, 216, 130)
    diff = ImageChops.difference(region(capture("Dragonfly-map"), box), region(art/"campaign-map-dragonfly.png", box))
    if max(ImageStat.Stat(diff).mean) > 4:
        raise ValueError("Fourth unlocked map emblem differs from original artwork")
    if region(capture("Dragonfly-pause"), (45, 57, 109, 121)).tobytes() != region(art/"dragonfly.png", (8, 8, 72, 72)).tobytes():
        raise ValueError("Pause portrait differs from the fourth retail emblem")
    return {"lair_samples": len(samples), "lair_exit": rows[-1]["room"], "score": int(rows[-1]["score"]),
            "entered": "WENTER", "captures": frames}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("trace", "log", "art"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    print(json.dumps(check(args.trace, args.log, args.art), indent=2))
