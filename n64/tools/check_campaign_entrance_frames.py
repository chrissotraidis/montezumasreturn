"""Compare the complete first gameplay framebuffer at each ordinary campaign entrance."""
import argparse
import json
import re
from pathlib import Path

from PIL import Image, ImageChops

from campaign_room_pacing import STAGES


def entrance_images(log, folder):
    images = []
    marker = re.compile(r"MR64 chain image stage=(\d+) input=1 frame=(\d+)")
    with log.open() as source:
        for line in source:
            match = marker.fullmatch(line.removeprefix("mupen64plus: IS64: ").strip())
            if match is None:
                continue
            stage, frame = map(int, match.groups())
            if stage != len(images) or stage >= len(STAGES):
                raise ValueError(f"unexpected stage {stage} at entrance {len(images)}")
            images.append(folder / f"frame-{frame}.png")
    if len(images) != len(STAGES):
        raise ValueError(f"expected all nine entrances, found {len(images)}")
    return images


def through_entrance(log, folder, last_stage):
    """Read the ordered entrance/exit receipts through the requested entrance."""
    expected = 2 * STAGES.index(last_stage) + 1
    images = {}
    marker = re.compile(r"MR64 chain image stage=(\d+) input=(\d+) frame=(\d+)")
    with log.open() as source:
        for line in source:
            line = line.removeprefix("mupen64plus: IS64: ").strip()
            if not line.startswith("MR64 chain image "):
                continue
            match = marker.fullmatch(line)
            if match is None:
                raise ValueError(f"malformed campaign image receipt in {log}")
            stage, tick, frame = map(int, match.groups())
            entering = len(images) % 2 == 0
            if stage != len(images) // 2 or tick < 1 or (tick == 1) != entering:
                raise ValueError(f"unexpected image receipt at stage {stage}, input {tick}")
            edge = "entrance" if entering else "exit"
            images[f"{STAGES[stage]} {edge} input {tick}"] = folder / f"frame-{frame}.png"
            if len(images) == expected:
                return images
    raise ValueError(f"missing image receipts through {last_stage} in {log}")


def compare(reference, candidate, labels=STAGES):
    results = {}
    for stage, first, second in zip(labels, reference, candidate, strict=True):
        with Image.open(first) as a, Image.open(second) as b:
            if a.size != (320, 240) or b.size != a.size:
                raise ValueError(f"{stage} requires two complete 320x240 frames")
            delta = ImageChops.difference(a.convert("RGB"), b.convert("RGB"))
            red, green, blue = delta.split()
            changed = ImageChops.lighter(ImageChops.lighter(red, green), blue)
            pixels = a.width * a.height
            results[stage] = dict(reference=first.name, candidate=second.name, pixels=pixels,
                                  changed_pixels=pixels - changed.histogram()[0], bounds=delta.getbbox())
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for side in ("reference", "candidate"):
        parser.add_argument(side + "_log", type=Path)
        parser.add_argument(side + "_frames", type=Path)
    parser.add_argument("--through-entrance", choices=STAGES,
                        help="compare every entrance and exit from New Game through this entrance")
    args = parser.parse_args()
    if args.through_entrance:
        first = through_entrance(args.reference_log, args.reference_frames, args.through_entrance)
        second = through_entrance(args.candidate_log, args.candidate_frames, args.through_entrance)
        if first.keys() != second.keys():
            raise ValueError("campaign exits occurred at different inputs")
        results = compare(first.values(), second.values(), first.keys())
    else:
        results = compare(entrance_images(args.reference_log, args.reference_frames),
                          entrance_images(args.candidate_log, args.candidate_frames))
    print(json.dumps(results, indent=2))
    raise SystemExit(int(any(row["changed_pixels"] for row in results.values())))
