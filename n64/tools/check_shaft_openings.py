"""Measure the Cat Caves and Rat Race shaft landmarks in private entrance captures."""
import argparse
import json
from statistics import mean

from PIL import Image, ImageChops, ImageStat


def cat_opening(image):
    # The gold square is surrounded by dark gray rock at the bottom of SEEYA.
    pixels = []
    for y in range(105, 136):
        for x in range(150, 176):
            red, green, blue = image.getpixel((x, y))
            if red - blue > 35 and green - blue > 15:
                pixels.append((x, y))
    if not pixels:
        raise ValueError("gold square missing from the Cat Caves shaft")
    xs, ys = zip(*pixels)
    box = [min(xs), min(ys), max(xs), max(ys)]
    # Require the landmark to be completely inside the search window.
    if box[0] <= 150 or box[1] <= 105 or box[2] >= 175 or box[3] >= 135:
        raise ValueError("Cat Caves landmark touches search boundary")
    rgb = [round(mean(image.getpixel(p)[c] for p in pixels), 2) for c in range(3)]
    return dict(edges=box, mean_rgb=rgb, pixels=len(pixels))


def rat_opening(image):
    # The center of the lit end wall meets a darker wall below it in WELCOME.
    rows = []
    for x in range(156, 165):
        green = [image.getpixel((x, y))[1] for y in range(125, 151)]
        if green[0] <= 50:
            raise ValueError("lit Rat Race wall missing at center")
        end = next((i for i in range(3, len(green)-2)
                    if max(green[i:i+3]) <= 50), None)
        if end is None:
            raise ValueError("lower edge of Rat Race wall missing")
        rows.append(125 + end - 1)
    return dict(edges=rows)


def compare(stage, retail_path, cartridge_path):
    measure = cat_opening if stage == "rec" else rat_opening
    with Image.open(retail_path) as native, Image.open(cartridge_path) as rom:
        if native.size != (320, 200) or rom.size != (320, 240):
            raise ValueError("expected 320x200 native and 320x240 cartridge captures")
        viewport = native.convert("RGB").crop((56, 36, 260, 164))
        native_rgb = viewport.resize(rom.size, Image.Resampling.NEAREST)
        rom_rgb = rom.convert("RGB")
        reference = measure(native_rgb)
        candidate = measure(rom_rgb)
        color = {}
        if stage == "rec":
            # Use the same native-defined interior for every candidate. Its
            # two-pixel inset leaves room for the geometry tolerance above.
            left, top, right, bottom = reference["edges"]
            interior = (left + 2, top + 2, right - 1, bottom - 1)
            if interior[2] <= interior[0] or interior[3] <= interior[1]:
                raise ValueError("native square is too small for the color comparison")
            difference = ImageChops.difference(native_rgb.crop(interior), rom_rgb.crop(interior))
            color = dict(interior_box=interior, interior_pixels=difference.width*difference.height,
                         mean_absolute_rgb_error=ImageStat.Stat(difference).mean)
    errors = [b-a for a, b in zip(reference["edges"], candidate["edges"])]
    return dict(stage=stage, native=reference, cartridge=candidate, edge_offsets=errors,
                within_two_pixels=max(map(abs, errors)) <= 2, **color)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("rec", "christ"))
    parser.add_argument("native")
    parser.add_argument("cartridge")
    args = parser.parse_args()
    result = compare(args.stage, args.native, args.cartridge)
    print(json.dumps(result, indent=2))
    raise SystemExit(int(not result["within_two_pixels"]))
