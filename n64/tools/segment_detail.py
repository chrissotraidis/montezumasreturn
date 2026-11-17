#!/usr/bin/env python3
"""Print one host-simulator segment tick by tick beside the reference.

Usage: n64/tools/segment_detail.py START [LENGTH]
"""
import csv
import math
from pathlib import Path
import struct
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]


def main() -> int:
    start = int(sys.argv[1])
    length = int(sys.argv[2]) if len(sys.argv) > 2 else 40
    import os
    replay = Path(os.environ.get("MR64_REPLAY", ROOT / "build/n64/fs/t1/t1rec.bin"))
    reference = Path(os.environ.get("MR64_REFERENCE", ROOT / "build/n64/ref/t1-replay-1/t1/trace.csv"))
    rec = replay.read_bytes()
    count, = struct.unpack_from(">I", rec, 8)
    ticks = [struct.unpack_from(">fH", rec, 12 + 6 * i) for i in range(count)]
    ref = {}
    with reference.open(newline="") as f:
        for row in csv.DictReader(f):
            t = int(row["tick"])
            if t in ref:
                break
            ref[t] = tuple(float(row[k]) for k in ("player_x", "player_y", "player_z", "yaw"))
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from segments import camera_file
    if "MR64_CAMERA" not in os.environ:
        os.environ["MR64_CAMERA"] = str(camera_file(reference))
    a, b, c = ref[start - 1], ref[start], ref[start + 1]
    dt0, dt1 = ticks[start - 2][0], ticks[start - 1][0]
    wrap = lambda x: (x + math.pi) % (2 * math.pi) - math.pi
    w = dt0 / (dt0 + dt1)   # velocity at the tick boundary
    v = [(b[i] - a[i]) / dt0 * (1 - w) + (c[i] - b[i]) / dt1 * w for i in range(3)]
    yaw_rate = wrap(b[3] - a[3]) / dt0 * (1 - w) + wrap(c[3] - b[3]) / dt1 * w
    cmd = [str(ROOT / os.environ.get("MR64_SIM", "build/n64/sim")), str(ROOT / "build/n64/fs/t1/level.bin"),
           str(replay), "from", str(start), *map(str, b[:3]),
           *map(str, v), str(b[3]), str(yaw_rate), str(length)]
    prev = b
    for line in subprocess.run(cmd, stdout=subprocess.PIPE, text=True, check=True).stdout.splitlines():
        if not line.startswith("MR64T "):
            continue
        p = line.split()
        k = int(p[1])
        q = [float(x) for x in p[2:6]]
        r, dt = ref[k + 1], ticks[k - 1][0]
        nv = [(q[i] - prev[i]) / dt for i in range(3)]
        rv = [(r[i] - ref[k][i]) / dt for i in range(3)]
        print(f"{k} {p[8]} n64 p {q[0]:8.3f} {q[1]:8.3f} {q[2]:8.3f} v {nv[0]:6.2f} {nv[1]:6.2f} {nv[2]:6.2f} "
              f"| ref p {r[0]:8.3f} {r[1]:8.3f} {r[2]:8.3f} v {rv[0]:6.2f} {rv[1]:6.2f} {rv[2]:6.2f} "
              f"| err {math.dist(q[:3], r[:3]):.3f} c{p[7]}")
        prev = q
    return 0


if __name__ == "__main__":
    sys.exit(main())
