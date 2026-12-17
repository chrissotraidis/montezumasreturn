"""Compare title, settled cave view and pause captures across two frontends."""
import argparse
import json

from PIL import Image, ImageChops, ImageStat


def viewport(path, box):
    with Image.open(path) as source:
        image = source.convert("RGB")
    if box is not None:
        left, top, right, bottom = box
        if not (0 <= left < right <= image.width and 0 <= top < bottom <= image.height):
            raise ValueError(f"viewport outside {path}")
        image = image.crop(box)
    return image.resize((320, 240), Image.Resampling.BOX)


def compare(reference, candidate, reference_box=None, candidate_box=None, *, hud_only=False):
    regions = (
        {"title_art": (16, 12, 304, 194)},
        {"health_and_hats": (23, 16, 89, 38), "score_and_treasure": (224, 16, 293, 38),
         "cave_scene": (16, 48, 304, 210)},
        {"pause_choices": (162, 30, 294, 175)},
    )
    errors = {}
    for ref, test, boxes in zip(reference, candidate, regions, strict=True):
        difference = ImageChops.difference(viewport(ref, reference_box), viewport(test, candidate_box))
        for name, box in boxes.items():
            if hud_only and name == "cave_scene":
                continue
            channels = ImageStat.Stat(difference.crop(box)).mean
            # The moving stone, enemies and lighting vary after landing. The
            # FZ vertex color bug exceeded 30 levels even with a matching HUD.
            limit = 24 if name == "cave_scene" else 6
            if max(channels) > limit:
                raise ValueError(f"{name} exceeds {limit} mean RGB levels per channel: {channels}")
            errors[name] = channels
    return errors


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hud-only", action="store_true",
                        help="Skip cave scenery only for legacy captures at different points in the fall")
    for side in ("reference", "candidate"):
        parser.add_argument(f"--{side}", nargs=3, required=True, metavar=("TITLE", "CAVE", "PAUSE"))
        parser.add_argument(f"--{side}-box", nargs=4, type=int, metavar=("LEFT", "TOP", "RIGHT", "BOTTOM"))
    args = parser.parse_args()
    print(json.dumps(compare(args.reference, args.candidate, args.reference_box, args.candidate_box,
                             hud_only=args.hud_only), indent=2))
