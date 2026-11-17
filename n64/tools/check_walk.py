#!/usr/bin/env python3
"""Check an N2 run log: rooms entered, falls through the floor, frame cost.

30 fps means every frame is shown within two NTSC fields (59.826 Hz, so
33.43 ms). Frame times include the wait for a free display buffer, so a
frame that lands on the second vertical blank measures just over 33.33 ms.

A fall-through is a tick where Max's sphere centre is below every floor of
the level near him: lower than the lowest room bound minus his radius.
"""
import json
from pathlib import Path
import re
import struct
import sys

ROOT = Path(__file__).resolve().parents[2]


def main() -> int:
    log = Path(sys.argv[1]).read_text(errors="replace")
    data = (ROOT / "build/n64/fs/t1/level.bin").read_bytes()
    rooms, textures = struct.unpack_from(">HH", data, 8)
    lowest = min(struct.unpack_from(">8s3f6h3f3f", data, 12 + 12 * textures + 108 * i)[11]
                 for i in range(rooms))
    entered = re.findall(r"MR64 room tick=(\d+) (\S+)", log)
    falls = [line for line in log.splitlines()
             if line.startswith("MR64T ") and float(line.split()[3]) < lowest - 0.5]
    frames = re.search(r"avg_us=(\d+) worst_us=(\d+) physics_worst_us=(\d+).*heap=(\d+)", log)
    result = {"rooms": [name for _, name in entered], "fell_through": len(falls),
              "frame_avg_ms": int(frames[1]) / 1000, "frame_worst_ms": int(frames[2]) / 1000,
              "physics_worst_ms": int(frames[3]) / 1000, "heap_bytes": int(frames[4]),
              "done": "MR64 DONE ok" in log}
    print(json.dumps(result))
    return 0 if result["done"] and not falls and result["frame_worst_ms"] <= 2000 / 59.826 else 1


if __name__ == "__main__":
    sys.exit(main())
