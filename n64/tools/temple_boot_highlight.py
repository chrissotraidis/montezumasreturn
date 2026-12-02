"""Locate the bright toe of Max's extended boot in the downward CANNY entrance view."""
import argparse
from collections import deque
import json
from pathlib import Path

from PIL import Image


def locate(path, native=False):
    with Image.open(path) as source:
        if source.size != ((320, 200) if native else (320, 240)):
            raise ValueError(f"unexpected framebuffer dimensions in {path}")
        image = source.convert("RGB")
    if native:
        # Measured retail viewport at 320x200. Keep indexed-color boundaries.
        image = image.crop((56, 36, 261, 164)).resize((320, 240), Image.Resampling.NEAREST)
    left, top, right, bottom = 162, 92, 202, 158
    points = set()
    for y in range(top, bottom):
        for x in range(left, right):
            rgb = image.getpixel((x, y))
            if min(rgb) >= 85 and max(rgb) - min(rgb) <= 42:
                points.add((x, y))
    groups = []
    while points:
        group = []
        queue = deque([points.pop()])
        while queue:
            x, y = queue.popleft()
            group.append((x, y))
            for neighbor in ((x-1, y), (x+1, y), (x, y-1), (x, y+1)):
                if neighbor in points:
                    points.remove(neighbor)
                    queue.append(neighbor)
        groups.append(group)
    groups.sort(key=len, reverse=True)
    if not groups or len(groups[0]) < 25 or (len(groups) > 1 and len(groups[1])*2 >= len(groups[0])):
        raise ValueError(f"missing or ambiguous boot highlight in {path}")
    xs, ys = zip(*groups[0])
    if min(xs) == left or max(xs) == right-1 or min(ys) == top or max(ys) == bottom-1:
        raise ValueError(f"highlight crosses the search boundary in {path}")
    return dict(pixels=len(xs), bounds=[min(xs), min(ys), max(xs), max(ys)],
                center=[sum(xs)/len(xs), sum(ys)/len(ys)])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("images", nargs="+", type=Path)
    parser.add_argument("--native", action="store_true", help="use the measured 320x200 Mac viewport")
    args = parser.parse_args()
    print(json.dumps([dict(image=p.name, **locate(p, args.native)) for p in args.images], indent=2))
