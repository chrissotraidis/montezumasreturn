"""Measure the Temple stair pearls using paired visible and hidden captures."""
import argparse
import json

import numpy as np
from PIL import Image


def changed_pixels(visible, hidden, native=False):
    expected = (320, 200) if native else (320, 240)
    images = []
    for path in (visible, hidden):
        with Image.open(path) as frame:
            if frame.size != expected:
                raise ValueError(f"expected {expected} capture at {path}")
            image = frame.convert("RGB")
            if native:
                image = image.crop((56, 36, 260, 164)).resize((320, 240), Image.Resampling.NEAREST)
            images.append(np.asarray(image))
    mask = np.any(images[0] != images[1], axis=2)
    # The cartridge HUD covers the upper and lower margins of the viewport.
    mask[:34] = False
    mask[220:] = False
    return mask


def describe(mask):
    y, x = np.nonzero(mask)
    if not x.size:
        return dict(pixels=0)
    return dict(pixels=int(x.size), center=[float(x.mean()), float(y.mean())],
                bounds=[int(x.min()), int(y.min()), int(x.max()), int(y.max())])


def fragment_coverage(native, cartridge):
    """How many pixels of each connected native fragment also changed on cartridge."""
    remaining = native.copy()
    fragments = []
    for y, x in zip(*np.nonzero(native)):
        if not remaining[y, x]:
            continue
        pending = [(int(y), int(x))]
        remaining[y, x] = False
        pixels = []
        while pending:
            row, col = pending.pop()
            pixels.append((row, col))
            for ny in range(max(0, row - 1), min(row + 2, native.shape[0])):
                for nx in range(max(0, col - 1), min(col + 2, native.shape[1])):
                    if remaining[ny, nx]:
                        remaining[ny, nx] = False
                        pending.append((ny, nx))
        rows, cols = zip(*pixels)
        fragments.append(dict(pixels=len(pixels), intersection=int(cartridge[rows, cols].sum()),
                              bounds=[min(cols), min(rows), max(cols), max(rows)]))
    return fragments


def measure(native, cartridge):
    if not native.any():
        raise ValueError("native pair contains no visible pearl pixels in the gameplay area")
    overlap = int(np.count_nonzero(native & cartridge))
    union = int(np.count_nonzero(native | cartridge))
    return dict(native=describe(native), cartridge=describe(cartridge),
                intersection=overlap, union=union, intersection_over_union=overlap / union,
                native_fragments=fragment_coverage(native, cartridge))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("native_visible")
    parser.add_argument("native_hidden")
    parser.add_argument("cartridge_visible")
    parser.add_argument("cartridge_hidden")
    args = parser.parse_args()
    result = measure(changed_pixels(args.native_visible, args.native_hidden, native=True),
                     changed_pixels(args.cartridge_visible, args.cartridge_hidden))
    print(json.dumps(result, indent=2))
