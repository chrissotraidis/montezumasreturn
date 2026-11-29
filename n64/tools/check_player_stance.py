"""Compare a downward-looking Temple stance against private bodyless captures."""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image


def silhouette(visible, hidden, native):
    images = []
    for path in (visible, hidden):
        with Image.open(path) as image:
            if native:
                if image.size != (320, 200):
                    raise ValueError("expected a 320 by 200 native capture")
                image = image.crop((56, 36, 261, 164))
            elif image.size != (640, 240):
                raise ValueError("expected a 640 by 240 Android core capture")
            images.append(np.asarray(image.convert("RGB").resize((160, 120), Image.Resampling.BICUBIC),
                                     dtype=np.int16))
    mask = np.max(np.abs(images[0] - images[1]), axis=2) > 12
    if mask[:35].any():
        raise ValueError("background or HUD changed in the paired captures")
    return mask


def compare(native, no_legs, cartridge, previous):
    original = silhouette(native, no_legs, True)
    port = silhouette(cartridge, previous, False)
    intersection = int(np.count_nonzero(original & port))
    union = int(np.count_nonzero(original | port))
    if not original.any() or not port.any():
        raise ValueError("missing standing silhouette")
    return {"native_pixels": int(original.sum()), "cartridge_pixels": int(port.sum()),
            "intersection_pixels": intersection, "union_pixels": union,
            "intersection_over_union": intersection / union}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("native", "no_legs", "cartridge", "previous"):
        parser.add_argument(name, type=Path)
    options = parser.parse_args()
    print(json.dumps(compare(**vars(options)), indent=2))
