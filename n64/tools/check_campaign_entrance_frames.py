"""Compare complete gameplay framebuffers at ordinary campaign entrances and exits."""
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


def transition_images(log, folder, last_entrance=None):
    """Read all transitions, or stop at the requested entrance of an ongoing run."""
    expected = 2 * STAGES.index(last_entrance) + 1 if last_entrance else 2 * len(STAGES)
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
            if stage >= len(STAGES) or stage != len(images) // 2 or tick < 1 or (tick == 1) != entering:
                raise ValueError(f"unexpected image receipt at stage {stage}, input {tick}")
            edge = "entrance" if entering else "exit"
            images[f"{STAGES[stage]} {edge} input {tick}"] = folder / f"frame-{frame}.png"
            if last_entrance and len(images) == expected:
                return images
    if len(images) != expected:
        raise ValueError(f"expected {expected} ordered image receipts in {log}, found {len(images)}")
    return images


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
    scope = parser.add_mutually_exclusive_group()
    scope.add_argument("--all-transitions", action="store_true", help="require all nine entrances and exits")
    scope.add_argument("--through-entrance", choices=STAGES,
                        help="compare every entrance and exit from New Game through this entrance")
    args = parser.parse_args()
    if args.through_entrance or args.all_transitions:
        first = transition_images(args.reference_log, args.reference_frames, args.through_entrance)
        second = transition_images(args.candidate_log, args.candidate_frames, args.through_entrance)
        if first.keys() != second.keys():
            raise ValueError("campaign exits occurred at different inputs")
        results = compare(first.values(), second.values(), first.keys())
    else:
        results = compare(entrance_images(args.reference_log, args.reference_frames),
                          entrance_images(args.candidate_log, args.candidate_frames))
    print(json.dumps(results, indent=2))
    raise SystemExit(int(any(row["changed_pixels"] for row in results.values())))
