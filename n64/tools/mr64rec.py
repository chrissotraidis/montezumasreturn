#!/usr/bin/env python3
"""Convert an original WM13 input recording (e.g. t1.rec) into an N64 replay.

Output (big-endian): "MR64RP01", u32 ticks, then per tick f32 dt and u16
action mask (n64/engine/input.h). The recording comes from the player's
disc; the output stays in build/.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import struct
import sys

FIXED = {b"SF": 6, b"EF": 10, b"PO": 14, b"RT": 6, b"SK": 4}
# Original default keys (x86 table 0x4f82cc) -> engine actions.
ACTIONS = {
    0xC8: 0,   # Up: forward
    0xD0: 1,   # Down: back
    0xCB: 2,   # Left: turn left
    0xCD: 3,   # Right: turn right
    0x1D: 4,   # Left Control: jump
    0x2A: 5,   # Left Shift: punch
    0x39: 6,   # Space: kick
    0xC9: 7,   # Page Up: glance up
    0xD1: 8,   # Page Down: glance down
    0x2C: 9,   # Z: slide left
    0x2D: 10,  # X: slide right
    0x3A: 11,  # Caps Lock: lock glance
}


def convert(data: bytes, key_lead: int = 0, dt_lag: int = 0) -> tuple[list[tuple[float, int]], dict]:
    if data[:4] != b"WM13":
        raise ValueError("expected a WM13 recording")
    offset, held, ticks, unknown = 4, 0, [], {}
    while offset < len(data):
        tag = data[offset:offset + 2]
        size = FIXED.get(tag, 6 if tag == b"UK" else 0)
        if not size:
            raise ValueError(f"unknown record {tag!r} at {offset:#x}")
        if tag == b"UK":
            count, = struct.unpack_from("<I", data, offset + 2)
            for i in range(count):
                down, scan = data[offset + 6 + 6 * i], data[offset + 7 + 6 * i]
                bit = ACTIONS.get(scan)
                if bit is None:
                    unknown[f"{scan:#04x}"] = unknown.get(f"{scan:#04x}", 0) + 1
                elif down:
                    held |= 1 << bit
                else:
                    held &= ~(1 << bit)
            size += count * 6
        elif tag == b"EF":
            _, dt = struct.unpack_from("<If", data, offset + 2)
            ticks.append((dt, held))
        offset += size
    if key_lead:
        # Key state recorded in frame k + lead drives tick k.
        held = [h for _, h in ticks[key_lead:]] + [ticks[-1][1]] * key_lead
        ticks = [(dt, h) for (dt, _), h in zip(ticks, held)]
    if dt_lag:
        # Tick k advances by the interval recorded dt_lag frames earlier.
        dts = [ticks[0][0]] * dt_lag + [dt for dt, _ in ticks[:-dt_lag]]
        ticks = [(dt, h) for dt, (_, h) in zip(dts, ticks)]
    return ticks, {"ticks": len(ticks), "seconds": sum(t for t, _ in ticks), "unmapped_keys": unknown,
                   "key_lead": key_lead, "dt_lag": dt_lag}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("recording", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--key-lead", type=int, default=1,
                        help="frames the key state leads the physics; the Temple trace shows 1")
    parser.add_argument("--dt-lag", type=int, default=0)
    args = parser.parse_args()
    ticks, report = convert(args.recording.read_bytes(), args.key_lead, args.dt_lag)
    out = bytearray(b"MR64RP01" + struct.pack(">I", len(ticks)))
    for dt, held in ticks:
        out += struct.pack(">fH", dt, held)
    args.output.write_bytes(out)
    print(json.dumps(report))
    return 0


if __name__ == "__main__":
    sys.exit(main())
