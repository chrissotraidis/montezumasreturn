"""Compare a downward-looking Temple stance against private bodyless captures."""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image


class BackgroundChanged(ValueError):
    """The reference pair differs outside the player region."""


def silhouette(visible, hidden, native, walking=False):
    images = []
    for path in (visible, hidden):
        with Image.open(path) as image:
            if native:
                if image.size != (320, 200):
                    raise ValueError("expected a 320 by 200 native capture")
                image = image.crop((56, 36, 261, 164))
            elif image.size not in ((320, 240), (640, 240)):
                raise ValueError("expected a 320 by 240 framebuffer or 640 by 240 Android core capture")
            images.append(np.asarray(image.convert("RGB").resize((160, 120), Image.Resampling.BICUBIC),
                                     dtype=np.int16))
    mask = np.max(np.abs(images[0] - images[1]), axis=2) > 12
    # The raised toe reaches higher in the walking clip. Check the clear side
    # margins too, so a moving background cannot count as a change in leg pose.
    border_changed = mask[:35].any()
    if walking:
        border_changed = mask[:20].any() or mask[:, :16].any() or mask[:, -16:].any()
    if border_changed:
        raise BackgroundChanged("background or HUD changed in the paired captures")
    return mask


def compare(native, no_legs, cartridge, previous, walking=False):
    original = silhouette(native, no_legs, True, walking)
    port = silhouette(cartridge, previous, False, walking)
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
    parser.add_argument("--walking", action="store_true", help="allow a raised toe and check both side margins")
    options = parser.parse_args()
    print(json.dumps(compare(**vars(options)), indent=2))
