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


def compare(reference, candidate):
    results = {}
    for stage, first, second in zip(STAGES, reference, candidate, strict=True):
        with Image.open(first) as a, Image.open(second) as b:
            if a.size != (320, 240) or b.size != a.size:
                raise ValueError(f"{stage} requires two complete 320x240 frames")
            delta = ImageChops.difference(a.convert("RGB"), b.convert("RGB"))
            if delta.getbbox():
                raise ValueError(f"{stage} entrance differs in pixel bounds {delta.getbbox()}")
            results[stage] = dict(reference=first.name, candidate=second.name, pixels=a.width * a.height)
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for side in ("reference", "candidate"):
        parser.add_argument(side + "_log", type=Path)
        parser.add_argument(side + "_frames", type=Path)
    args = parser.parse_args()
    print(json.dumps(compare(entrance_images(args.reference_log, args.reference_frames),
                             entrance_images(args.candidate_log, args.candidate_frames)), indent=2))
