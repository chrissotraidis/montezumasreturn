"""Compare the WENTER ceiling and wall in retail and cartridge opening captures."""
import argparse
import json

from PIL import Image, ImageStat


def measure(image):
    width, height = image.size

    def band(top, bottom):
        return ImageStat.Stat(image.crop((width // 4, top, 3 * width // 4, bottom))).mean

    rows = range(height // 4, height // 2)
    edge = max(rows, key=lambda y: sum(band(y - 1, y)) - sum(band(y, y + 1)))
    if edge <= height // 4 + 1 or edge >= height // 2 - 1:
        raise ValueError("missing interior ceiling-to-wall edge")
    ceiling = band(height // 4, edge - 1)
    wall = band(edge + 1, height // 2)
    if sum(ceiling) - sum(wall) < 25 or ceiling[1] <= ceiling[2]:
        raise ValueError("expected a green-brown ceiling above a darker wall")
    return dict(edge_row=edge, height=height, ceiling_rgb=ceiling, wall_rgb=wall)


def compare(retail_path, cartridge_path):
    with Image.open(retail_path) as retail, Image.open(cartridge_path) as cartridge:
        if retail.size != (320, 200) or cartridge.size != (320, 240):
            raise ValueError("expected a 320x200 retail frame and a 320x240 cartridge frame")
        # The low-memory native game draws this opening inside a stone HUD surround.
        original = measure(retail.convert("RGB").crop((56, 36, 260, 164)))
        port = measure(cartridge.convert("RGB"))
    error_rows = abs(port["edge_row"] - original["edge_row"] * port["height"] / original["height"])
    color_error = max(abs(a - b) for key in ("ceiling_rgb", "wall_rgb")
                      for a, b in zip(original[key], port[key]))
    if error_rows > 2 or color_error > 6:
        raise ValueError(f"WENTER edge differs by {error_rows:.2f} rows, maximum band RGB error {color_error:.2f}")
    return dict(retail=original, cartridge=port, edge_error_cartridge_rows=error_rows,
                max_band_channel_error=color_error)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("retail")
    parser.add_argument("cartridge")
    args = parser.parse_args()
    print(json.dumps(compare(args.retail, args.cartridge), indent=2))
