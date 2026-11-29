"""Check the frames and restored stage of one assembled title-load run."""
import argparse
import hashlib
import json
from pathlib import Path
import re

from PIL import Image, ImageChops


def check(phase, run):
    result = json.loads((run / "result.json").read_text())
    log = (run / "ares/log.txt").read_text()
    capture = {}
    for label, frame in re.findall(r"MR64 cold-pak ([\w-]+) frame=(\d+)", log):
        path = run / "ares" / f"frame-{frame}.png"
        with Image.open(path) as image:
            assert image.size == (320, 240)
            capture[label] = image.convert("RGB")
    if phase == "success":
        assert set(capture) == {"selector", "cat-play", "cat-pause", "cat-resume"}
        assert "MR64 title restored rom:/rec/ generation=1 stage=4.783995" in log
        assert "ok cold Cat title restore and resume" in result["done"]
    else:
        assert set(capture) == {"selector", "damaged", "back", "temple-select", "temple-play"}
        assert "MR64 menu pak saving=0 result=0 generation=1 stage=1.584000" in log
        assert "ok damaged Cat rollback and Temple title restore" in result["done"]
        before = capture["selector"]
        notice = capture["damaged"]
        # The selector remains on Cat. Only the notice panel and its lettering
        # should change between these two captures.
        delta = ImageChops.difference(before, notice).getbbox()
        assert delta and 48 <= delta[0] < delta[2] <= 273 and 159 <= delta[1] < delta[3] <= 184, delta
        glyphs = notice.crop((49, 160, 271, 181)).getdata()
        assert sum(r > 120 and g > 100 and r > b for r, g, b in glyphs) > 40
        assert ImageChops.difference(capture["selector"], capture["temple-select"]).getbbox()
    assert len({frame.tobytes() for frame in capture.values()}) >= 3
    assert "MR64 pak saved" not in log
    seed = run.parent / "seed.pak"
    image = run / "saves/Nintendo 64/n5_campaign_cold_pak.pak"
    assert image.read_bytes() == seed.read_bytes()
    assert result["memory_flush_wait_seconds"] >= 31
    return {"phase": phase, "captures": list(capture),
            "pak_sha256": hashlib.sha256(image.read_bytes()).hexdigest(), "done": result["done"]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("success", "rollback"))
    parser.add_argument("run", type=Path)
    args = parser.parse_args()
    print(json.dumps(check(args.phase, args.run), indent=2))
