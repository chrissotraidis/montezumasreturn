"""Compare the top of the gold opening in the INCOME passage to the native view."""
import argparse
import json

from PIL import Image


def opening_rows(image):
    # At the center of the passage, the gold background is visible below
    # the stone lintel and above the platform and the first-person boots.
    def gold(x, y):
        red, green, blue = image.getpixel((x, y))
        return red > 140 and red - green > 35 and green - blue > 40

    rows = []
    for x in range(152, 169):
        row = next((y for y in range(85, 125) if all(gold(x, y + dy) for dy in range(4))), None)
        if row is None or gold(x, row - 1):
            raise ValueError(f"missing top edge of the INCOME opening at column {x}")
        rows.append(row)
    return rows


def compare(retail_path, cartridge_path):
    with Image.open(retail_path) as retail, Image.open(cartridge_path) as cartridge:
        if retail.size != (320, 200) or cartridge.size != (320, 240):
            raise ValueError("expected 320x200 retail and 320x240 cartridge captures")
        viewport = retail.convert("RGB").crop((56, 36, 260, 164))
        native_rows = opening_rows(viewport.resize(cartridge.size, Image.Resampling.NEAREST))
        cartridge_rows = opening_rows(cartridge.convert("RGB"))
    error = max(abs(a - b) for a, b in zip(native_rows, cartridge_rows))
    return dict(native_rows=native_rows, cartridge_rows=cartridge_rows, max_error_rows=error)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("retail")
    parser.add_argument("cartridge")
    args = parser.parse_args()
    report = compare(args.retail, args.cartridge)
    print(json.dumps(report, indent=2))
    # One native viewport row occupies 1.875 rows at cartridge resolution.
    raise SystemExit(int(report["max_error_rows"] > 2))
