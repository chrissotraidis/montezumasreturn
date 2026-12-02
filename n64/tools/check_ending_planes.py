"""Measure the decoder's Y, Cb and Cr samples against its linked movie."""
import argparse
import json
from pathlib import Path
import re
import subprocess


def compare(movie, log):
    frames = (300, 1450)
    width, height = 320, 192
    size = width * height
    stride = size * 3 // 2
    raw = subprocess.check_output([
        "ffmpeg", "-nostdin", "-v", "error", "-i", str(movie),
        "-vf", "select='eq(n,300)+eq(n,1450)'", "-fps_mode", "passthrough",
        "-pix_fmt", "yuv420p", "-f", "rawvideo", "-",
    ])
    if len(raw) != stride * len(frames):
        raise ValueError("incomplete reference decode")
    rows = {}
    for line in log.read_text().splitlines():
        if "MR64 plane sample=" not in line:
            continue
        match = re.search(r"MR64 plane sample=(\d+) y=(\d+) yuv=([0-9a-f]{96})$", line)
        if not match:
            raise ValueError("malformed decoder plane row")
        key = tuple(map(int, match.groups()[:2]))
        if key in rows:
            raise ValueError("duplicate decoder plane row")
        rows[key] = bytes.fromhex(match[3])
    if set(rows) != {(frame, y) for frame in frames for y in range(8, height, 24)}:
        raise ValueError("unexpected or missing decoder plane rows")
    results = {}
    for i, frame in enumerate(frames):
        picture = raw[i*stride:(i+1)*stride]
        errors = [[], [], []]
        for y in range(8, height, 24):
            row = rows[frame, y]
            for col, x in enumerate(range(10, width, 20)):
                chroma = (y//2)*(width//2) + x//2
                indices = (y*width+x, size+chroma, size+size//4+chroma)
                for c, index in enumerate(indices):
                    errors[c].append(abs(picture[index]-row[3*col+c]))
        results[frame] = {name: dict(samples=len(e), exact=e.count(0), mean_error=sum(e)/len(e))
                          for name, e in zip(("Y", "Cb", "Cr"), errors)}
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("movie", type=Path)
    parser.add_argument("log", type=Path)
    args = parser.parse_args()
    print(json.dumps(compare(args.movie, args.log), indent=2))
