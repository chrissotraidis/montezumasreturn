#!/usr/bin/env python3
"""Write a RetroArch touch overlay in the style of the owner's Harkinian Pad.

Harkinian Pad (github.com/chrissotraidis/harkinianpad, docs/touch-controls-design.md)
uses translucent near-black circles with a two-point white rim and white labels,
a blue A, green B, red Start and amber C buttons, and a stick with a blue knob.
This script draws that art with Pillow (no game data) and writes landscape and
portrait overlays. Inputs use ParaLLEl N64's RetroPad mapping: RetroPad B is
N64 A, Y is N64 B, L2 is Z, L/R are L/R, and the right analog half-axes are the
C buttons.

Usage: harkinian_overlay.py OUTPUT_DIR
"""

import argparse
from pathlib import Path

from PIL import Image, ImageDraw

SUPERSAMPLE = 4
IMAGE = 192  # final square image size in pixels

IDLE = (10, 10, 10, 97)
RIM = (255, 255, 255, 148)
LABEL = (255, 255, 255, 235)
COLORS = {
    "a": (20, 89, 224, 148),
    "b": (13, 140, 61, 148),
    "c": (242, 171, 31, 122),
    "start": (173, 31, 41, 133),
    "neutral": IDLE,
}


# Letters as strokes in a unit box (y down), so the art needs no system font
# and the same Pillow version writes the same bytes on any machine.
GLYPHS = {
    "A": [[(-.73, .85), (0, -.86), (.73, .85)], [(-.43, .23), (.43, .23)]],
    "B": [[(-.60, .85), (-.60, -.85), (.20, -.85), (.56, -.58), (.56, -.25), (.23, 0), (-.60, 0)],
          [(.23, 0), (.66, .23), (.66, .58), (.27, .85), (-.60, .85)]],
    "Z": [[(-.68, -.85), (.68, -.85), (-.68, .85), (.68, .85)]],
    "L": [[(-.55, -.85), (-.55, .85), (.60, .85)]],
    "R": [[(-.60, .85), (-.60, -.85), (.25, -.85), (.60, -.56), (.60, -.22), (.25, .05), (-.60, .05)],
          [(.05, .05), (.65, .85)]],
}


def glyph(draw, letter, cx, cy, unit, width, fill):
    for path in GLYPHS[letter]:
        points = [(cx + x * unit, cy + y * unit) for x, y in path]
        draw.line(points, fill=fill, width=int(width), joint="curve")
        for x, y in (points[0], points[-1]):
            draw.ellipse([x - width / 2, y - width / 2, x + width / 2, y + width / 2], fill=fill)


def triangle(draw, cx, cy, r, direction, fill):
    dx, dy = {"up": (0, -1), "down": (0, 1), "left": (-1, 0), "right": (1, 0)}[direction]
    px, py = -dy, dx
    tip = (cx + dx * r, cy + dy * r)
    base = (cx - dx * r * 0.8, cy - dy * r * 0.8)
    draw.polygon([tip, (base[0] + px * r * 0.95, base[1] + py * r * 0.95),
                  (base[0] - px * r * 0.95, base[1] - py * r * 0.95)], fill=fill)


def button(path, color, label=None, arrow=None, pill=False):
    s = IMAGE * SUPERSAMPLE
    w, h = (s, s // 2) if pill else (s, s)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    rim = 2.0 / 66 * s * 1.6  # two points on a 66-point button, thickened for scaling
    radius = h * (0.48 if pill else 0.5)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, fill=RIM)
    d.rounded_rectangle([rim, rim, w - 1 - rim, h - 1 - rim], radius=radius - rim, fill=color)
    if arrow:
        triangle(d, w / 2, h / 2, h * 0.16, arrow, LABEL)
    elif label:
        unit, width = (h * 0.27, h * 0.085) if pill else (h * 0.17, h * 0.055)
        glyph(d, label, w / 2, h / 2, unit, width, LABEL)
    img.resize((w // SUPERSAMPLE, h // SUPERSAMPLE), Image.LANCZOS).save(path)


def stick(base_path, knob_path):
    s = IMAGE * SUPERSAMPLE
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    rim = 2.0 / 150 * s * 1.6
    d.ellipse([0, 0, s - 1, s - 1], fill=(255, 255, 255, 107))
    d.ellipse([rim, rim, s - 1 - rim, s - 1 - rim], fill=(10, 10, 10, 77))
    img.resize((IMAGE, IMAGE), Image.LANCZOS).save(base_path)
    knob = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(knob)
    rim = 2.0 / 64 * s * 1.6
    d.ellipse([0, 0, s - 1, s - 1], fill=(255, 255, 255, 158))
    d.ellipse([rim, rim, s - 1 - rim, s - 1 - rim], fill=(87, 158, 209, 173))
    knob.resize((IMAGE, IMAGE), Image.LANCZOS).save(knob_path)


# name, image, RetroPad input, size in points (iPhone sizes), centre (x, y) as
# fractions of the screen, and an optional point offset for diamond groups.
# Landscape follows Harkinian Pad's accepted iPhone layout. L, R and Start sit
# on the upper rail as in its iPad grip, since N64 L/R save and load in Pause.
LANDSCAPE = [
    ("stick", "stick-base.png", "analog_left", 116, (0.1672, 0.7620)),
    ("z", "z.png", "l2", 52, (0.1999, 0.5267)),
    ("a", "a.png", "b", 52, (0.9386, 0.7783)),
    ("b", "b.png", "y", 52, (0.8562, 0.7016)),
    ("d-up", "d-up.png", "up", 44, (0.0853, 0.3202)),
    ("d-left", "d-left.png", "left", 44, (0.0347, 0.4199)),
    ("d-right", "d-right.png", "right", 44, (0.1360, 0.4199)),
    ("d-down", "d-down.png", "down", 44, (0.0697, 0.5294)),
    ("c-up", "c-up.png", "r_y_minus", 40, (0.9276, 0.4202)),
    ("c-down", "c-down.png", "r_y_plus", 40, (0.9271, 0.6015)),
    ("c-left", "c-left.png", "r_x_minus", 40, (0.8774, 0.5122)),
    ("c-right", "c-right.png", "r_x_plus", 40, (0.9791, 0.5131)),
    ("l", "l.png", "l", 76, (0.0640, 0.1522)),
    ("r", "r.png", "r", 76, (0.9360, 0.1522)),
    ("start", "start.png", "start", 44, (0.8453, 0.1522)),
]

# Portrait keeps the same groups below RetroArch's top-aligned picture.
PORTRAIT = [
    ("stick", "stick-base.png", "analog_left", 116, (0.25, 0.86)),
    ("z", "z.png", "l2", 52, (0.40, 0.75)),
    ("a", "a.png", "b", 52, (0.86, 0.85)),
    ("b", "b.png", "y", 52, (0.68, 0.83)),
    ("d-up", "d-up.png", "up", 44, (0.13, 0.62)),
    ("d-left", "d-left.png", "left", 44, (0.06, 0.67)),
    ("d-right", "d-right.png", "right", 44, (0.20, 0.67)),
    ("d-down", "d-down.png", "down", 44, (0.13, 0.72)),
    ("c-up", "c-up.png", "r_y_minus", 40, (0.72, 0.62)),
    ("c-down", "c-down.png", "r_y_plus", 40, (0.72, 0.72)),
    ("c-left", "c-left.png", "r_x_minus", 40, (0.62, 0.67)),
    ("c-right", "c-right.png", "r_x_plus", 40, (0.82, 0.67)),
    ("l", "l.png", "l", 76, (0.14, 0.53)),
    ("r", "r.png", "r", 76, (0.86, 0.53)),
    ("start", "start.png", "start", 44, (0.50, 0.53)),
]

# Reference screens in points: iPhone 17 Pro landscape and portrait.
SCREENS = {"landscape": (874, 402, LANDSCAPE), "portrait": (402, 874, PORTRAIT)}


def overlay_lines(index, name, width, height, controls):
    lines = [f'overlay{index}_name = "{name}"', f"overlay{index}_full_screen = true",
             f"overlay{index}_normalized = true", f"overlay{index}_range_mod = 1.5",
             f"overlay{index}_alpha_mod = 2.0",
             # As in RetroArch's own N64 overlay: auto-scale keeps the buttons
             # round, and wider landscape screens push the two grips apart.
             f"overlay{index}_aspect_ratio = {width / height:.6f}",
             f"overlay{index}_auto_x_separation = true",
             f"overlay{index}_auto_y_separation = {'true' if width > height else 'false'}"]
    descs = []
    for key, image, bind, size, (x, y) in controls:
        pill = key in ("l", "r")
        rx = size / 2 / width
        ry = (size / 4 if pill else size / 2) / height
        shape = "rect" if pill else "radial"
        if key == "stick":
            # The knob is 43% of the base, as in Harkinian Pad. RetroArch draws a
            # movable image at its descriptor size and moves it with the touch;
            # range_mod widens its hit area back to the whole base.
            # The base is drawn first so the knob stays on top.
            descs.append((f'"null,{x:.4f},{y:.4f},radial,{rx:.4f},{ry:.4f}"', image, "stick-base"))
            descs.append((f'"{bind},{x:.4f},{y:.4f},radial,{rx * .43:.4f},{ry * .43:.4f}"',
                          "stick-knob.png", key))
        else:
            descs.append((f'"{bind},{x:.4f},{y:.4f},{shape},{rx:.4f},{ry:.4f}"', image, key))
    # RetroArch's auto-rotate follows an overlay_next link between the
    # "landscape" and "portrait" layouts. A tiny, imageless target in the
    # top corner provides it without a visible rotate button.
    descs.append(('"overlay_next,0.0010,0.0010,rect,0.0010,0.0010"', None, "rotate"))
    lines.append(f"overlay{index}_descs = {len(descs)}")
    for i, (desc, image, key) in enumerate(descs):
        lines.append(f"overlay{index}_desc{i} = {desc}")
        if image:
            lines.append(f'overlay{index}_desc{i}_overlay = "harkinian/{image}"')
        if key == "rotate":
            other = "portrait" if width > height else "landscape"
            lines.append(f'overlay{index}_desc{i}_next_target = "{other}"')
        if key == "stick":
            lines += [f"overlay{index}_desc{i}_movable = true",
                      f"overlay{index}_desc{i}_saturate_pct = 0.75",
                      f"overlay{index}_desc{i}_range_mod = {1 / .43 * 1.2:.2f}"]
    return lines


CONFIG = "montezuma-harkinian-n64.cfg"


def write(out):
    """Write the overlay's configuration and art under out; return the cfg path."""
    art = out / "harkinian"
    art.mkdir(parents=True, exist_ok=True)
    button(art / "a.png", COLORS["a"], "A")
    button(art / "b.png", COLORS["b"], "B")
    button(art / "z.png", COLORS["neutral"], "Z")
    button(art / "start.png", COLORS["start"], arrow="right")
    button(art / "l.png", COLORS["neutral"], "L", pill=True)
    button(art / "r.png", COLORS["neutral"], "R", pill=True)
    for direction in ("up", "down", "left", "right"):
        button(art / f"d-{direction}.png", COLORS["neutral"], arrow=direction)
        button(art / f"c-{direction}.png", COLORS["c"], arrow=direction)
    stick(art / "stick-base.png", art / "stick-knob.png")
    lines = ["# Harkinian Pad style N64 overlay for Montezuma's Return! (generated)",
             f"overlays = {len(SCREENS)}"]
    for index, (name, (width, height, controls)) in enumerate(SCREENS.items()):
        lines += overlay_lines(index, name, width, height, controls)
    (out / CONFIG).write_text("\n".join(lines) + "\n")
    return out / CONFIG


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    print(write(parser.parse_args().output))


if __name__ == "__main__":
    main()
