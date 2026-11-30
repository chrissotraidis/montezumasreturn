"""Check center patches of the four vertical bands in a VI control capture."""
import argparse
import json

from PIL import Image, ImageStat


def measure(path):
    with Image.open(path) as source:
        image = source.convert("RGB")
    width, height = image.size
    if width < 56 or height < 7:
        raise ValueError("image too small to sample four 7x7 patches")
    medians = []
    for eighth in (1, 3, 5, 7):
        x, y = width * eighth // 8, height // 2
        patch = image.crop((x - 3, y - 3, x + 4, y + 4))
        medians.append(ImageStat.Stat(patch).median)
    targets = [(255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 255)]
    passed = all(abs(value - target) < 32 for rgb, band in zip(medians, targets)
                 for value, target in zip(rgb, band))
    return dict(size=image.size, medians=medians, passed=passed)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("capture")
    args = parser.parse_args()
    result = measure(args.capture)
    print(json.dumps(result, indent=2))
    raise SystemExit(int(not result["passed"]))
