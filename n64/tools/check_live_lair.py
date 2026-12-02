"""Match every fixed-clock Lair controller sample between both earned campaign maps."""
import argparse
import csv
import json
from pathlib import Path
import re


def check_frames(log, data, art):
    from PIL import Image, ImageChops, ImageStat

    captures = re.findall(r"^MR64 transfer image ([\w-]+) frame=(\d+)$", data, re.M)
    names = ["Cat-results", "Lair-map", "Lair-entry", *["Lair-gameplay"] * 3,
             "Lair-results", "Dragonfly-map", "Dragonfly-entry"]
    if [label for label, _ in captures] != names:
        raise ValueError("missing or unordered Lair framebuffer captures")
    gameplay = re.findall(r"^MR64 live Lair (\d+) (\S+) [^\n]*\nMR64 transfer image Lair-gameplay ", data, re.M)
    if [int(tick) for tick, _ in gameplay] != [12000, 30000, 45000]:
        raise ValueError("unexpected controller input for Lair gameplay capture")
    numbers = [int(number) for _, number in captures]
    if numbers != sorted(set(numbers)):
        raise ValueError("expected distinct, increasing presentation frames")
    errors = {}
    for label, number in captures:
        with Image.open(log.parent / f"frame-{number}.png") as image:
            image.load()
            if image.size != (320, 240):
                raise ValueError(f"invalid {label} framebuffer dimensions")
            if label not in ("Lair-map", "Dragonfly-map"):
                continue
            stage = label.split("-")[0].lower()
            x = 144 if stage == "lair" else 184
            bounds = (x, 98, x + 32, 130)
            with Image.open(art / f"campaign-map-{stage}.png") as original:
                diff = ImageChops.difference(image.convert("RGB").crop(bounds),
                                             original.convert("RGB").crop(bounds))
            errors[stage] = ImageStat.Stat(diff).mean
            if max(errors[stage]) > 4:
                raise ValueError(f"{label} differs from the retail emblem")
    return {"capture_frames": numbers, "gameplay_rooms": [room for _, room in gameplay],
            "map_emblem_mean_rgb_error": errors}


def compare(host, log, art=None):
    with host.open(newline="") as source:
        rows = list(csv.DictReader(source))
    if rows[0]["room"] != "ASTARTT" or rows[-1]["room"] != "UNDONE" or rows[-1]["state"] != "4":
        raise ValueError("Host route did not complete Lair from its original entrance")
    data = log.read_text()
    markers = ("title restored rom:/rec/", "transfer image Cat-results", "transfer image Lair-map",
               "campaign entered rom:/un/ room=ASTARTT", "transfer image Lair-entry", "transfer image Lair-results",
               "transfer image Dragonfly-map", "campaign entered rom:/water/ room=WENTER",
               "transfer image Dragonfly-entry", "DONE ok full live Lair and earned Dragonfly")
    end = 0
    for marker in markers:
        start = data.find(marker, end)
        if start < 0:
            raise ValueError(f"Missing or unordered {marker}")
        end = start + len(marker)
    samples = re.findall(r"^MR64 live Lair (\d+) ([^\n]+)$", data, re.MULTILINE)
    if len(samples) != len(rows)-1:
        raise ValueError(f"Expected {len(rows)-1} samples, found {len(samples)}")
    fields = ("room", "player_x", "player_y", "player_z", "yaw", "stage_seconds", "health", "score", "lives", "treasure")
    for i, ((number, sample), row) in enumerate(zip(samples, rows[1:]), 1):
        if int(number) != i or sample.split() != [row[k] for k in fields]:
            raise ValueError(f"Lair input {i}: {sample} vs {[row[k] for k in fields]}")
    return {"matched_inputs": len(samples), "score": int(rows[-1]["score"]), "hats": int(rows[-1]["lives"]),
            "treasure": int(rows[-1]["treasure"]), "exit": rows[-1]["room"], "next": "WENTER",
            **(check_frames(log, data, art) if art else {})}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("host", type=Path)
    parser.add_argument("log", type=Path)
    parser.add_argument("--art", type=Path, help="check captured frames and earned map emblems against campaign art")
    args = parser.parse_args()
    print(json.dumps(compare(args.host, args.log, args.art), indent=2))
