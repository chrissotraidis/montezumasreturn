"""Compare the four bright pearl centers at the neutral Circus entrance."""
import argparse
import json
from statistics import mean

from PIL import Image


def bright_regions(image):
    pixels = image.load()
    bright = {(x, y) for y in range(62, 105) for x in range(320)
              if min(pixels[x, y]) >= 150}
    result = []
    while bright:
        region = [bright.pop()]
        for x, y in region:
            for neighbor in ((x-1, y), (x+1, y), (x, y-1), (x, y+1)):
                if neighbor in bright:
                    bright.remove(neighbor)
                    region.append(neighbor)
        if len(region) >= 20:
            result.append(set(region))
    return sorted(result, key=center)


def center(region):
    return tuple(round(mean(axis)) for axis in zip(*region))


def centers(image):
    return [center(region) for region in bright_regions(image)]


def compare(native, cartridge):
    if native.size != (320, 200) or cartridge.size != (320, 240):
        raise ValueError("expected 320x200 native and 320x240 cartridge captures")
    native = native.crop((56, 36, 260, 164)).resize(cartridge.size, Image.Resampling.NEAREST)
    native, cartridge = native.convert("RGB"), cartridge.convert("RGB")
    first, second = bright_regions(native), bright_regions(cartridge)
    reference, candidate = [center(r) for r in first], [center(r) for r in second]
    if len(reference) != 4:
        raise ValueError("expected four native landmarks at the neutral entrance")
    match = len(candidate) == 4 and all(abs(a-b) <= 3 for p, q in zip(reference, candidate)
                                        for a, b in zip(p, q))
    coverage = []
    if match:
        for a, b in zip(first, second):
            both = a & b
            errors = [tuple(abs(x - y) for x, y in zip(native.getpixel(xy), cartridge.getpixel(xy)))
                      for xy in both]
            error = [mean(channel) for channel in zip(*errors)] if errors else None
            coverage.append(dict(native_pixels=len(a), cartridge_pixels=len(b),
                                 intersection=len(both), union=len(a | b),
                                 mean_absolute_rgb_error=error))
    return dict(native=reference, cartridge=candidate, within_three_pixels=match,
                bright_core_coverage=coverage)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("native")
    parser.add_argument("cartridge")
    args = parser.parse_args()
    with Image.open(args.native) as native, Image.open(args.cartridge) as rom:
        result = compare(native, rom)
    print(json.dumps(result))
    raise SystemExit(int(not result["within_three_pixels"]))
