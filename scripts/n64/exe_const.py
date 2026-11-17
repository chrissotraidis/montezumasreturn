#!/usr/bin/env python3
"""Print constants from the retail wmonte.exe by virtual address (for study only).

Usage: scripts/n64/exe_const.py 0x4e422a:f 0x4e422e:d ...   (f float, d double, i int32)
"""
import struct
import sys
from pathlib import Path

EXE = Path(__file__).resolve().parents[2] / "local/retail-us/DATA/wmonte.exe"
SECTIONS = [(0x410000, 0x0e0000, 0x0c1800, 104448), (0x400000, 0x010000, 0x000400, 791552)]


def offset(va: int) -> int:
    rva = va - 0x400000
    for _, start, file_off, size in SECTIONS:
        if start <= rva < start + size:
            return file_off + rva - start
    raise ValueError(f"{va:#x} is not in initialized code or data")


def main() -> None:
    data = EXE.read_bytes()
    for arg in sys.argv[1:]:
        address, _, kind = arg.partition(":")
        va = int(address, 16)
        fmt = {"f": "<f", "d": "<d", "i": "<i"}[kind or "f"]
        value, = struct.unpack_from(fmt, data, offset(va))
        print(f"{va:#x} {kind or 'f'} {value!r}")


if __name__ == "__main__":
    main()
