#!/usr/bin/env python3
"""Convert a native feedback trace (campaign.csv) into an N64 replay.

Each row's active_scans (DirectInput scan codes held during that tick) and
sim_dt become one replay tick. Output format as n64/tools/mr64rec.py.
"""
import argparse
import csv
from pathlib import Path
import struct

from mr64rec import ACTIONS


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("trace", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--key-lead", type=int, default=0)
    args = parser.parse_args()
    ticks = []
    with args.trace.open(newline="") as f:
        for row in csv.DictReader(f):
            held = 0
            for scan in filter(None, row["active_scans"].split(":")):
                bit = ACTIONS.get(int(scan, 16))
                if bit is not None:
                    held |= 1 << bit
            ticks.append((float(row["sim_dt"]), held))
    if args.key_lead:
        held = [h for _, h in ticks[args.key_lead:]] + [ticks[-1][1]] * args.key_lead
        ticks = [(dt, h) for (dt, _), h in zip(ticks, held)]
    out = bytearray(b"MR64RP01" + struct.pack(">I", len(ticks)))
    for dt, held in ticks:
        out += struct.pack(">fH", dt, held)
    args.output.write_bytes(out)
    print(f"{len(ticks)} ticks")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
