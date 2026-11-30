"""Measure campaign shaft landmarks in private entrance captures."""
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


def monkey_opening(image):
    # The right boot can occlude the right edge. Measure the left half of the tile.
    pixels = []
    for y in range(94, 151):
        for x in range(135, 163):
            red, green, blue = image.getpixel((x, y))
            if red - blue > 40 and green - blue > 20:
                pixels.append((x, y))
    if not pixels:
        raise ValueError("missing gold tile at the Monkey entrance")
    xs, ys = zip(*pixels)
    left, top, bottom = min(xs), min(ys), max(ys)
    if left == 135 or top == 94 or bottom == 150 or max(xs) != 162:
        raise ValueError("incomplete left half of the Monkey entrance tile")
    return dict(edges=[left, top, bottom])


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


def lair_opening(image):
    # The lighter floor meets the dark walls on either side of Max's boots.
    columns = [15, 31, 47, 63, 79, 95, 240, 256, 272, 288, 304]
    edges = []
    for x in columns:
        red = [image.getpixel((x, y))[0] for y in range(132, 234)]
        if max(red[:3]) > 65:
            raise ValueError(f"Lair shaft wall missing above floor at column {x}")
        edge = next((i for i in range(3, len(red) - 2) if min(red[i:i+3]) > 65), None)
        if edge is None:
            raise ValueError(f"Lair shaft floor missing at column {x}")
        edges.append(132 + edge)
    return dict(columns=columns, edges=edges)


def lair_trouser_rows(image):
    # First solid red fabric on each leg. A 3x3 patch excludes texture speckles.
    def fabric(x, y):
        red, green, blue = image.getpixel((x, y))
        return red > 55 and red > 2 * green and red - blue > 28

    rows = []
    for columns in (range(105, 145), range(170, 208)):
        for y in range(100, 216):
            if any(all(fabric(x+dx, y+dy) for dy in range(3) for dx in range(3)) for x in columns):
                rows.append(y)
                break
        else:
            raise ValueError("missing trouser leg in Lair entrance")
    return rows


def compare(stage, retail_path, cartridge_path, require_fall_pose=False):
    measure = {"rec": cat_opening, "un": lair_opening, "platter": monkey_opening, "christ": rat_opening}[stage]
    with Image.open(retail_path) as native, Image.open(cartridge_path) as rom:
        if native.size != (320, 200) or rom.size != (320, 240):
            raise ValueError("expected 320x200 native and 320x240 cartridge captures")
        viewport = native.convert("RGB").crop((56, 36, 260, 164))
        native_rgb = viewport.resize(rom.size, Image.Resampling.NEAREST)
        rom_rgb = rom.convert("RGB")
        reference = measure(native_rgb)
        candidate = measure(rom_rgb)
        pose = {}
        if require_fall_pose:
            if stage != "un":
                raise ValueError("the trouser landmark requires the Lair entrance")
            native_rows = lair_trouser_rows(native_rgb)
            rom_rows = lair_trouser_rows(rom_rgb)
            pose = dict(native_trouser_rows=native_rows, cartridge_trouser_rows=rom_rows,
                        trouser_offsets=[b-a for a, b in zip(native_rows, rom_rows)])
        color = {}
        if stage in ("rec", "platter"):
            # Use the same native-defined interior for every candidate. Its
            # two-pixel inset leaves room for the geometry tolerance above.
            if stage == "platter":
                left, top, bottom = reference["edges"]
                right = 162
            else:
                left, top, right, bottom = reference["edges"]
            interior = (left + 2, top + 2, right - 1, bottom - 1)
            if interior[2] <= interior[0] or interior[3] <= interior[1]:
                raise ValueError("native square is too small for the color comparison")
            difference = ImageChops.difference(native_rgb.crop(interior), rom_rgb.crop(interior))
            color = dict(interior_box=interior, interior_pixels=difference.width*difference.height,
                         mean_absolute_rgb_error=ImageStat.Stat(difference).mean)
    errors = [b-a for a, b in zip(reference["edges"], candidate["edges"])]
    return dict(stage=stage, native=reference, cartridge=candidate, edge_offsets=errors,
                within_two_pixels=max(map(abs, errors + pose.get("trouser_offsets", []))) <= 2, **color, **pose)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("rec", "un", "platter", "christ"))
    parser.add_argument("native")
    parser.add_argument("cartridge")
    parser.add_argument("--require-fall-pose", action="store_true", help="also compare both legs in Lair")
    args = parser.parse_args()
    result = compare(args.stage, args.native, args.cartridge, args.require_fall_pose)
    print(json.dumps(result, indent=2))
    raise SystemExit(int(not result["within_two_pixels"]))
