"""Verify the earned standalone Temple exit note through Play Again on virtual Android."""
import argparse
import hashlib
import json
from pathlib import Path

from PIL import Image


def check_picture(path, region, expected):
    with Image.open(path) as frame:
        if frame.size != (640, 240):
            raise ValueError(f"expected a complete 640x240 Android video frame at {path}")
        digest = hashlib.sha256(frame.convert("RGB").crop(region).tobytes()).hexdigest()
    if digest != expected:
        raise ValueError(f"{path.name} differs from the reviewed pixels in {region}")
    return digest


def check(log, scorecard, restart):
    text = log.read_text()
    receipts = (
        "MR64 menu screen=1 selection=1 stage=0.000000",
        "MR64 pak loaded slot=B generation=75725 bytes=12808 crc=a948176d",
        "MR64 menu pak saving=0 result=0 generation=75725 stage=1211.104492",
        "MR64 menu screen=8 selection=1 stage=1211.344360",
        "MR64 menu screen=8 selection=0 stage=1211.344360",
        "MR64 menu new_game stage=0.000000 score=0",
        "MR64 menu screen=2 selection=0 stage=0.000000",
        "loaded card retained all 32768 bytes",
    )
    for receipt in receipts:
        _, found, text = text.partition(receipt)
        if not found:
            raise ValueError(f"missing or out-of-order restore receipt: {receipt}")
    # The complete score tablet includes the earned time and Play Again selection.
    tablet = check_picture(scorecard, (44, 22, 596, 218),
                           "6be0eab21b7740c35e76e4c674f2b429f0f57bf93fdfbbd5c9103d144eecfecf")
    # Upper-right HUD reads zero points and 0/84 treasures after the restart.
    hud = check_picture(restart, (476, 12, 628, 53),
                        "520c1b973b5e3a3cfdf34cd2b704e8b19d2d5bf956446a378a6b6a12f642e108")
    return dict(slot="B", generation=75725, scorecard_sha256=tablet, restart_hud_sha256=hud)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("log", "scorecard", "restart"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    print(json.dumps(check(args.log, args.scorecard, args.restart), indent=2))
