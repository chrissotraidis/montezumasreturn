"""Compare the two captured N64 finale frames with the same encoded pictures."""
import argparse
import json
from pathlib import Path
import subprocess

from PIL import Image, ImageChops, ImageStat


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("movie", type=Path)
    parser.add_argument("captures", type=Path)
    parser.add_argument("--require-coherent", action="store_true",
                        help="require the completed ares playback log with no cache-coherence reports")
    args = parser.parse_args()
    if args.require_coherent:
        log = (args.captures / "log.txt").read_text()
        if "MR64 DONE ok finale played through last frame" not in log:
            raise SystemExit("Incomplete ending playback")
        if "not cache coherent" in log or "relative CPU cacheline was dirty" in log:
            raise SystemExit("Cache-coherence report during ending playback")
    frames = (300, 1450)
    select = "+".join(f"eq(n,{frame})" for frame in frames)
    decoded = subprocess.check_output([
        "ffmpeg", "-nostdin", "-v", "error", "-i", str(args.movie),
        "-vf", f"select='{select}'", "-fps_mode", "passthrough",
        "-pix_fmt", "rgb24", "-f", "rawvideo", "-",
    ])
    size = (320, 192)
    stride = size[0] * size[1] * 3
    if len(decoded) != len(frames) * stride:
        raise SystemExit("Incomplete reference decode")
    errors = {}
    for i, frame in enumerate(frames):
        reference = Image.frombytes("RGB", size, decoded[i * stride:(i + 1) * stride])
        with Image.open(args.captures / f"frame-{frame}.png") as screen:
            if screen.size != size:
                raise SystemExit(f"Unexpected N64 dimensions for frame {frame}")
            delta = ImageChops.difference(reference, screen.convert("RGB"))
        errors[frame] = sum(ImageStat.Stat(delta).mean) / 3
        if errors[frame] > 2:
            raise SystemExit(f"Frame {frame} differs by {errors[frame]:.3f} mean RGB levels")
    print(json.dumps(errors, indent=2))


if __name__ == "__main__":
    main()
