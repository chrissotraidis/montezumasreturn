#!/usr/bin/env python3
"""Make the Apple app icons from port/apple/AppIcon/app-icon-1024.png."""
from pathlib import Path
import subprocess
import tempfile

from PIL import Image, ImageDraw, ImageFilter

ICONS = Path(__file__).resolve().parents[1] / "port/apple/AppIcon"
IOS = {"Icon-29": (2, 3), "Icon-40": (2, 3), "Icon-60": (2, 3), "Icon-76": (2,), "Icon-83.5": (2,)}


def mac_tile(master):
    """macOS icons sit inside a rounded square with a soft shadow and margin."""
    canvas = Image.new("RGBA", (1024, 1024))
    size, offset = 824, 100
    mask = Image.new("L", (size, size))
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, size - 1, size - 1), radius=185, fill=255)
    shadow = Image.new("RGBA", (1024, 1024))
    shadow.paste((0, 0, 0, 110), (offset, offset + 12), mask)
    canvas.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(18)))
    tile = master.resize((size, size), Image.LANCZOS).convert("RGBA")
    tile.putalpha(mask)
    canvas.alpha_composite(tile, (offset, offset))
    return canvas


def main():
    master = Image.open(ICONS / "app-icon-1024.png").convert("RGB")
    for name, scales in IOS.items():
        points = float(name.split("-")[1])
        for scale in scales:
            pixels = round(points * scale)
            master.resize((pixels, pixels), Image.LANCZOS).save(ICONS / f"{name}@{scale}x.png")
    tile = mac_tile(master)
    with tempfile.TemporaryDirectory() as tmp:
        iconset = Path(tmp) / "icon.iconset"
        iconset.mkdir()
        # 512 pt at 2x adds a megabyte for Finder's largest preview only.
        for points in (16, 32, 128, 256, 512):
            for scale in ((1, 2) if points < 512 else (1,)):
                suffix = "" if scale == 1 else "@2x"
                tile.resize((points * scale,) * 2, Image.LANCZOS).save(iconset / f"icon_{points}x{points}{suffix}.png")
        subprocess.run(["iconutil", "-c", "icns", str(iconset), "-o", str(ICONS / "icon.icns")], check=True)


if __name__ == "__main__":
    main()
