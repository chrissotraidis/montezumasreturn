#!/usr/bin/env python3
"""Write a Mupen64Plus FZ touchscreen skin in the style of Harkinian Pad.

FZ (Touchscreen > Custom skin) imports a flat ZIP of PNG files plus skin.ini.
Each control has a picture, pressed pictures (NAME-holdX.png) and a mask whose
solid colors name the N64 input under each pixel; skin.ini lists those colors.
Button positions come from the FZ touchscreen profile (the built-in "Analog"
layout works), so the skin only supplies art and hit areas.

The art reuses harkinian_overlay.py's shapes and colors: translucent dark
circles with a white rim, a blue A, green B, amber C buttons, a red Start and a
blue stick knob. It is drawn with Pillow and contains no game data.

Usage: harkinian_fz_skin.py OUTPUT.zip
"""

import argparse
import io
import zipfile
from pathlib import Path

from PIL import Image, ImageDraw

from harkinian_overlay import COLORS, GLYPHS, LABEL, RIM, triangle

SS = 4  # supersampling for the visible art; masks are drawn without it

# Sizes in pixels on FZ's 1280 x 720 reference screen, scaled from Harkinian
# Pad's iPhone point sizes (402-point landscape height -> 720 pixels).
BTN = 96      # A, B, Z (52 pt)
SMALL = 80    # Start and D-pad arrows (44 pt)
CBTN = 72     # C buttons (40 pt)
STICK = 208   # stick base (116 pt); the knob is 43% of it
PILL = (136, 68)  # L and R (76 pt wide)

MASK = {
    "Du": 0xFF0000, "Dru": 0xFFFC00, "Dr": 0x00FFF0, "Drd": 0xFF9600,
    "Dd": 0xCC00FF, "Dld": 0xA000FF, "Dl": 0xD62D4D, "Dlu": 0x00FF5A,
    "Cu": 0x00E0CA, "Cr": 0xFF635C, "Cd": 0x84A1D5, "Cl": 0x5A6B1F,
    "A": 0x007F46, "B": 0x4B4B4B, "L": 0xFFB400, "R": 0x6B1F49,
    "Z": 0x42A6EC, "S": 0xB45D5D, "Sen": 0x888888,
}


def rgb(key):
    v = MASK[key]
    return (v >> 16 & 255, v >> 8 & 255, v & 255, 255)


def pressed(color):
    r, g, b, a = color
    return (min(255, r + 40), min(255, g + 40), min(255, b + 40), min(255, a * 2))


def draw_button(d, box, color, label=None, arrow=None, pill=False, scale=SS):
    x0, y0, x1, y1 = [v * scale for v in box]
    w, h = x1 - x0, y1 - y0
    rim = max(2 * scale, h * 0.05)
    radius = h * (0.48 if pill else 0.5)
    d.rounded_rectangle([x0, y0, x1 - 1, y1 - 1], radius=radius, fill=RIM)
    d.rounded_rectangle([x0 + rim, y0 + rim, x1 - 1 - rim, y1 - 1 - rim], radius=radius - rim, fill=color)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    if arrow:
        triangle(d, cx, cy, h * 0.16, arrow, LABEL)
    elif label:
        unit, width = (h * 0.27, h * 0.085) if pill else (h * 0.17, h * 0.055)
        for path in GLYPHS[label]:
            pts = [(cx + x * unit, cy + y * unit) for x, y in path]
            d.line(pts, fill=LABEL, width=int(width), joint="curve")
            for x, y in (pts[0], pts[-1]):
                d.ellipse([x - width / 2, y - width / 2, x + width / 2, y + width / 2], fill=LABEL)


def art(size, parts, hold=None):
    """parts: (key, box, color, label, arrow, pill). hold: key drawn pressed."""
    w, h = size
    img = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for key, box, color, label, arrow, pill in parts:
        draw_button(d, box, pressed(color) if key == hold else color, label, arrow, pill)
    return img.resize((w, h), Image.LANCZOS)


def mask(size, parts):
    img = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for key, box, *_ in parts:
        x0, y0, x1, y1 = box
        pill = _[-1]
        d.rounded_rectangle([x0, y0, x1 - 1, y1 - 1], radius=(y1 - y0) * (0.48 if pill else 0.5), fill=rgb(key))
    return img


def png(image):
    buf = io.BytesIO()
    image.save(buf, "PNG", optimize=True)
    return buf.getvalue()


def single(name, key, size, color, label=None, arrow=None, pill=False):
    w, h = size
    parts = [(key, (0, 0, w, h), color, label, arrow, pill)]
    return {f"{name}.png": art(size, parts), f"{name}-hold{key}.png": art(size, parts, key),
            f"{name}-mask.png": mask(size, parts)}


def group(name, size, parts):
    files = {f"{name}.png": art(size, parts), f"{name}-mask.png": mask(size, parts)}
    for key, *_ in parts:
        files[f"{name}-hold{key}.png"] = art(size, parts, key)
    return files


def dpad():
    s = SMALL
    size = (3 * s, 3 * s)
    n = COLORS["neutral"]
    arrows = [("Du", (s, 0, 2 * s, s), "up"), ("Dd", (s, 2 * s, 2 * s, 3 * s), "down"),
              ("Dl", (0, s, s, 2 * s), "left"), ("Dr", (2 * s, s, 3 * s, 2 * s), "right")]
    parts = [(k, b, n, None, a, False) for k, b, a in arrows]
    picture = art(size, parts)
    m = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(m)
    # Corners are diagonals so a thumb between two arrows presses both.
    for key, box in (("Dlu", (0, 0, s, s)), ("Dru", (2 * s, 0, 3 * s, s)),
                     ("Dld", (0, 2 * s, s, 3 * s)), ("Drd", (2 * s, 2 * s, 3 * s, 3 * s))):
        d.rectangle([box[0], box[1], box[2] - 1, box[3] - 1], fill=rgb(key))
    for key, box, _ in arrows:
        d.rectangle([box[0], box[1], box[2] - 1, box[3] - 1], fill=rgb(key))
    # The centre is left without a color, as a dead zone.
    return {"dpad.png": picture, "dpad-mask.png": m}


def stick():
    s = STICK * SS
    base = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(base)
    rim = s * 0.02
    d.ellipse([0, 0, s - 1, s - 1], fill=(255, 255, 255, 107))
    d.ellipse([rim, rim, s - 1 - rim, s - 1 - rim], fill=(10, 10, 10, 77))
    k = int(s * 0.43)
    knob = Image.new("RGBA", (k, k), (0, 0, 0, 0))
    d = ImageDraw.Draw(knob)
    rim = k * 0.05
    d.ellipse([0, 0, k - 1, k - 1], fill=(255, 255, 255, 158))
    d.ellipse([rim, rim, k - 1 - rim, k - 1 - rim], fill=(87, 158, 209, 173))
    whole = base.copy()
    whole.alpha_composite(knob, ((s - k) // 2, (s - k) // 2))
    small = lambda im: im.resize((im.width // SS, im.height // SS), Image.LANCZOS)
    return {"analog-back.png": small(base), "analog-fore.png": small(knob), "analog.png": small(whole)}


def fps_digits():
    # FZ's optional frame counter: a dark plate and stroke digits.
    seg = {"0": "abcfed", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd",
           "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg"}
    lines = {"a": ((0, 0), (1, 0)), "b": ((1, 0), (1, 1)), "c": ((1, 1), (1, 2)), "d": ((0, 2), (1, 2)),
             "e": ((0, 1), (0, 2)), "f": ((0, 0), (0, 1)), "g": ((0, 1), (1, 1))}
    files = {}
    for ch, on in seg.items():
        img = Image.new("RGBA", (24 * SS, 40 * SS), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        for name in on:
            (x0, y0), (x1, y1) = lines[name]
            d.line([(4 * SS + x0 * 16 * SS, 4 * SS + y0 * 16 * SS), (4 * SS + x1 * 16 * SS, 4 * SS + y1 * 16 * SS)],
                   fill=LABEL, width=3 * SS)
        files[f"fps-{ch}.png"] = img.resize((24, 40), Image.LANCZOS)
    plate = Image.new("RGBA", (98 * SS, 56 * SS), (0, 0, 0, 0))
    ImageDraw.Draw(plate).rounded_rectangle([0, 0, 98 * SS - 1, 56 * SS - 1], radius=12 * SS, fill=(10, 10, 10, 120))
    files["fps.png"] = plate.resize((98, 56), Image.LANCZOS)
    return files


def skin_ini():
    lines = ["[INFO]", "name=Harkinian Pad", "referenceScreenWidth=1280", "referenceScreenHeight=720",
             "fps-numx=27", "fps-numy=50", "fps-minPixels=75", "split-AB=True", "split-C=True", "",
             "[MASK_COLOR]"]
    lines += [f"{k}={v:06X}" for k, v in MASK.items()]
    return ("\n".join(lines) + "\n").encode()


def build():
    files = {}
    files.update(stick())
    files.update(dpad())
    files.update(single("buttonA", "A", (BTN, BTN), COLORS["a"], "A"))
    files.update(single("buttonB", "B", (BTN, BTN), COLORS["b"], "B"))
    files.update(single("buttonZ", "Z", (BTN, BTN), COLORS["neutral"], "Z"))
    files.update(single("buttonS", "S", (SMALL, SMALL), COLORS["start"], arrow="right"))
    files.update(single("buttonL", "L", PILL, COLORS["neutral"], "L", pill=True))
    files.update(single("buttonR", "R", PILL, COLORS["neutral"], "R", pill=True))
    files.update(single("buttonSen", "Sen", (SMALL, SMALL), COLORS["neutral"]))
    for key, arrow in (("Cu", "up"), ("Cd", "down"), ("Cl", "left"), ("Cr", "right")):
        files.update(single(f"button{key}", key, (CBTN, CBTN), COLORS["c"], arrow=arrow))
    # Grouped A/B as in Harkinian Pad: B up and to the left of A.
    b = BTN
    files.update(group("groupAB", (b * 2 + 8, int(b * 1.6)),
                       [("B", (0, 0, b, b), COLORS["b"], "B", None, False),
                        ("A", (b + 8, int(b * 0.6), 2 * b + 8, int(b * 1.6)), COLORS["a"], "A", None, False)]))
    c = CBTN
    files.update(group("groupC", (3 * c, 3 * c),
                       [("Cu", (c, 0, 2 * c, c), COLORS["c"], None, "up", False),
                        ("Cd", (c, 2 * c, 2 * c, 3 * c), COLORS["c"], None, "down", False),
                        ("Cl", (0, c, c, 2 * c), COLORS["c"], None, "left", False),
                        ("Cr", (2 * c, c, 3 * c, 2 * c), COLORS["c"], None, "right", False)]))
    files.update(fps_digits())
    out = {name: png(img) for name, img in files.items()}
    out["skin.ini"] = skin_ini()
    return out


def write(path):
    files = build()
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for name in sorted(files):
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, files[name])
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    print(write(parser.parse_args().output))


if __name__ == "__main__":
    main()
