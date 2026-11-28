"""Compare a contiguous Cat-to-Lair cartridge run with the earned host recordings."""
import argparse
import csv
import json
from pathlib import Path
import re

from PIL import Image


def rows(path):
    with path.open(newline="") as source:
        return list(csv.DictReader(source))


def check(host_cat, host_lair, log, temple_results):
    expected = {"Cat": host_cat[1:], "Lair": []}
    # The controller pauses before the stage step on ticks 60..69.
    step = 0
    for tick in range(86):
        if not 60 <= tick < 70:
            step += 1
        expected["Lair"].append(host_lair[step])
    if len(host_cat) != 800 or step + 1 != len(host_lair):
        raise ValueError("Incomplete host recording")
    data = log.read_text()
    ordered = ["campaign entered rom:/t1/", "Temple retired", "campaign entered rom:/rec/ room=SEEYA",
               "title restored rom:/rec/ generation=1 stage=" + host_cat[0]["stage_seconds"],
               "transfer image Cat-results", "transfer image Lair-map", "earned Cat Caves map",
               "Cat retired", "campaign entered rom:/un/ room=ASTARTT", "transfer image Lair-entry",
               "transfer image Lair-pause", "transfer image Lair-HUD", "DONE ok earned Cat map to playable Lair"]
    offset = 0
    for marker in ordered:
        at = data.find(marker, offset)
        if at < 0:
            raise ValueError(f"Missing or unordered {marker}")
        offset = at + len(marker)
    fields = ("room", "player_x", "player_y", "player_z", "yaw", "stage_seconds", "health", "score", "lives", "treasure")
    for name, reference in expected.items():
        samples = re.findall(rf"^MR64 transfer {name} (\d+) ([^\n]+)$", data, re.MULTILINE)
        if len(samples) != len(reference):
            raise ValueError(f"{name} expected {len(reference)} ticks, saw {len(samples)}")
        for tick, ((number, payload), row) in enumerate(zip(samples, reference)):
            if int(number) != tick or payload.split() != [row[field] for field in fields]:
                raise ValueError(f"{name} tick {tick}: {payload} vs {[row[f] for f in fields]}")
    frames = dict(re.findall(r"^MR64 transfer image ([\w-]+) frame=(\d+)$", data, re.MULTILINE))
    images = {}
    for name in ("Cat-results", "Lair-map", "Lair-entry", "Lair-pause", "Lair-HUD"):
        image = Image.open(log.parent / f"frame-{frames[name]}.png").convert("RGB")
        if image.size != (320, 240):
            raise ValueError(f"Invalid {name} framebuffer")
        images[name] = image
    # On both result panels the selected action occupies the same solid row.
    label = (106, 148, 184, 168)
    reference = Image.open(temple_results).convert("RGB").crop(label)
    if len(reference.getcolors(2000)) < 5 or images["Cat-results"].crop(label).tobytes() != reference.tobytes():
        raise ValueError("First Cat results frame differs from the verified Temple Stage Map label")
    return dict(cat_ticks=len(expected["Cat"]), lair_ticks=len(expected["Lair"]), frames=frames,
                cat_score=int(host_cat[-1]["score"]), lair_room=host_lair[-1]["room"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("cat_csv", "lair_csv", "cartridge_log", "temple_results_png"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    print(json.dumps(check(rows(args.cat_csv), rows(args.lair_csv), args.cartridge_log, args.temple_results_png), indent=2))
