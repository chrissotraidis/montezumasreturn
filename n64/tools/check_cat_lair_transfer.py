"""Compare a contiguous Cat-to-Lair cartridge run with the earned host recordings."""
import argparse
import csv
import json
from pathlib import Path
import re

from PIL import Image, ImageChops, ImageStat


def rows(path):
    with path.open(newline="") as source:
        return list(csv.DictReader(source))


def check(host_cat, host_lair, log, temple_results, campaign_art, reference_pause, reference_hud):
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
    def crop(path, bounds):
        with Image.open(path) as image:
            return image.convert("RGB").crop(bounds)

    # At unit scale the portrait is an exact copy of the original 64px emblem.
    actual = images["Lair-pause"].crop((45, 57, 109, 121))
    if actual.tobytes() != crop(campaign_art / "lair.png", (8, 8, 72, 72)).tobytes():
        raise ValueError("Lair pause portrait differs from LVICON2")
    map_icon = (144, 98, 176, 130)
    error = ImageChops.difference(images["Lair-map"].crop(map_icon),
                                  crop(campaign_art / "campaign-map-lair.png", map_icon))
    if max(ImageStat.Stat(error).mean) > 4:  # RGBA16 quantization
        raise ValueError("Earned map differs from the unlocked Lair emblem")
    rail = (29, 19, 126, 29)
    if images["Lair-pause"].crop(rail).tobytes() != crop(reference_pause, rail).tobytes():
        raise ValueError("Lair portrait caption obscures the top carved rail")
    health = (31, 39, 84, 44)
    for name in ("Lair-entry", "Lair-HUD"):
        if images[name].crop(health).tobytes() != crop(reference_hud, health).tobytes():
            raise ValueError(f"{name} differs from the retail full-health HUD")
    return dict(cat_ticks=len(expected["Cat"]), lair_ticks=len(expected["Lair"]), frames=frames,
                cat_score=int(host_cat[-1]["score"]), lair_room=host_lair[-1]["room"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("cat_csv", "lair_csv", "cartridge_log", "temple_results_png", "campaign_art",
                "reference_pause", "reference_hud"):
        parser.add_argument(arg, type=Path, nargs="?" if arg=="lair_csv" else None)
    parser.add_argument("--refresh-lair-oracle", nargs=3, type=Path, metavar=("SIM", "LEVEL", "RECORDING"),
                        help="Generate Lair input expectations with the current host simulator")
    args = parser.parse_args()
    if bool(args.refresh_lair_oracle)==bool(args.lair_csv):
        parser.error("Supply either a recorded Lair CSV or --refresh-lair-oracle")
    if args.refresh_lair_oracle:
        from check_cat_entry import entry_rows
        lair = entry_rows(*args.refresh_lair_oracle, "un")
    else:
        lair = rows(args.lair_csv)
    print(json.dumps(check(rows(args.cat_csv), lair, args.cartridge_log, args.temple_results_png,
                           args.campaign_art, args.reference_pause, args.reference_hud), indent=2))
