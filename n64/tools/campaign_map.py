#!/usr/bin/env python3
"""Assemble the earned campaign maps and stage portraits from the player's retail archive."""
from io import BytesIO
from pathlib import Path
import argparse
import sys

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.formats.wpr import WprArchive


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    archive = WprArchive(args.archive.read_bytes())

    def bitmap(name):
        return Image.open(BytesIO(archive.read(name))).convert("RGB")

    image = bitmap("PYR.BMP")
    if image.size != (640, 480):
        raise ValueError("unexpected retail map dimensions")
    positions = [(320, 136), (240, 228), (320, 228), (400, 228),
                 (196, 325), (278, 325), (360, 325), (442, 325), (320, 413)]
    background = image
    for count, filename in ((2, "campaign-map.png"), (3, "campaign-map-lair.png"), (4, "campaign-map-dragonfly.png"), (5, "campaign-map-monkey.png"), (6, "campaign-map-circus.png"),
                            (7, "campaign-map-spikes.png"), (8, "campaign-map-rat.png"), (9, "campaign-map-halls.png")):
        image = background.copy()
        for stage, (x, y) in enumerate(positions):
            name = f"LVICON{'' if stage < count else 'U'}{stage}.BMP"
            icon = bitmap(name)
            mask = icon.convert("L").point(lambda value: 255 if value else 0)
            image.paste(icon, (x - icon.width // 2, y - icon.height // 2), mask)
        image.resize((320, 240), Image.Resampling.LANCZOS).save(args.output / filename)
    for index, name in ((1, "cat"), (2, "lair"), (3, "dragonfly"), (4, "monkey"), (5, "circus"), (6, "spikes"), (7, "rat"), (8, "halls")):
        portrait = bitmap("LEVFRAME.BMP")
        portrait.paste(bitmap(f"LVICON{index}.BMP"), (8, 8))
        portrait.save(args.output / f"{name}.png")


if __name__ == "__main__":
    main()
