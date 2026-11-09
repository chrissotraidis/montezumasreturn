#!/usr/bin/env python3
"""Inspect the retail engine's WM13 input recordings without executing them."""
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import struct
import sys


# Whole-record widths including the two-byte tag, confirmed by the original
# playback reader and its skip-marker scanner.
FIXED = {b"SF": 6, b"EF": 10, b"PO": 14, b"RT": 6, b"SK": 4}


def inspect(path):
    data = path.read_bytes()
    if data[:4] != b"WM13":
        raise ValueError(f"{path}: expected WM13 header")
    offset = 4
    current = None
    frames = key_events = 0
    duration = 0.0
    tags = Counter()
    markers = []
    while offset < len(data):
        tag = data[offset:offset + 2]
        size = FIXED.get(tag, 6 if tag == b"UK" else 0)
        if not size:
            raise ValueError(f"{path}: unknown replay tag {tag!r} at {offset:#x}")
        if offset + size > len(data):
            raise ValueError(f"{path}: truncated {tag!r} record at {offset:#x}")
        if tag == b"UK":
            count, = struct.unpack_from("<I", data, offset + 2)
            size += count * 6
            if offset + size > len(data):
                raise ValueError(f"{path}: truncated keyboard payload at {offset:#x}")
            key_events += count
        elif tag == b"SF":
            number, = struct.unpack_from("<I", data, offset + 2)
            if current is not None or number != frames + 1:
                raise ValueError(f"{path}: non-sequential start frame {number} at {offset:#x}")
            current = number
        elif tag == b"EF":
            number, dt = struct.unpack_from("<If", data, offset + 2)
            if number != current or not math.isfinite(dt) or dt < 0.0:
                raise ValueError(f"{path}: invalid end frame {number} at {offset:#x}")
            frames += 1
            duration += dt
            current = None
        elif tag == b"SK":
            marker, = struct.unpack_from("<H", data, offset + 2)
            markers.append({"offset": offset, "marker": marker, "frame": current})
        tags[tag.decode("ascii")] += 1
        offset += size
    if current is not None or frames == 0:
        raise ValueError(f"{path}: replay does not end with a complete frame")
    return {
        "file": str(path), "sha256": hashlib.sha256(data).hexdigest(),
        "format": "WM13", "bytes": len(data), "frames": frames,
        "recorded_seconds": duration, "keyboard_events": key_events,
        "records": dict(sorted(tags.items())), "skip_markers": markers,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recordings", type=Path, nargs="+")
    args = parser.parse_args()
    try:
        report = [inspect(path) for path in args.recordings]
    except (OSError, ValueError) as exc:
        parser.exit(1, f"replay audit: {exc}\n")
    json.dump(report, sys.stdout, indent=2)
    print()


if __name__ == "__main__":
    main()
