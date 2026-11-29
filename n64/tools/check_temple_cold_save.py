"""Verify a new Temple save and a separate title load against ParaLLEl port one."""
import argparse
import json
from pathlib import Path
import re
import struct
import zlib


def once(pattern, log):
    # Some RetroArch configurations mirror identical guest messages to two streams.
    values = set(re.findall(pattern, log))
    if len(values) != 1:
        raise ValueError(f"expected one distinct result for {pattern}")
    return values.pop()


def check(first_log, cold_log, memory):
    first, cold = first_log.read_text(), cold_log.read_text()
    note = r"slot=([AB]) generation=(\d+) bytes=(\d+) "
    slot, generation, size, pages, crc = once("MR64 pak saved " + note + r"pages=(\d+) crc=([0-9a-f]{8})", first)
    if once("MR64 pak loaded " + note + r"crc=([0-9a-f]{8})", cold) != (slot, generation, size, crc):
        raise ValueError("loaded note differs from the saved note")
    clock = r" result=0 generation=(\d+) stage=([0-9]+\.[0-9]+)"
    saved = once("MR64 menu pak saving=1" + clock, first)
    restored = once("MR64 menu pak saving=0" + clock, cold)
    if saved != restored or saved[0] != generation or generation != "1" or float(saved[1]) <= 0:
        raise ValueError("expected the first generation and the same positive stage clock")
    sequence = ("MR64 menu screen=1 selection=0 stage=0.000000",
                "MR64 menu screen=1 selection=1 stage=0.000000", "MR64 pak loaded",
                "MR64 menu pak saving=0", f"MR64 menu screen=2 selection=0 stage={saved[1]}")
    remaining = cold
    for marker in sequence:
        _, found, remaining = remaining.partition(marker)
        if not found:
            raise ValueError(f"missing or unordered title load event: {marker}")
    if "MR64 pak saved" in cold:
        raise ValueError("expected a title load into play without another save")

    container = memory.read_bytes()
    if len(container) != 296960:
        raise ValueError("expected a ParaLLEl-N64 save RAM container")
    pak = container[2048:2048 + 32768]
    directory = [pak[i:i+32] for i in range(768, 1280, 32)]
    # The ordinary Temple notes use the MR64/HB namespace, TEMPLE name and A/B extension.
    name = bytes.fromhex("2d1e2629251e").ljust(16, b"\0")
    notes = [entry for entry in directory if entry[:6] == b"MR64HB" and entry[16:] == name
             and entry[12] == 0x1A + ord(slot) - ord("A")]
    if len(notes) != 1:
        raise ValueError("missing or duplicate Temple directory entry")
    page = int.from_bytes(notes[0][6:8], "big")
    seen = set()
    payload = bytearray()
    while page != 1:
        if page in seen or not 5 <= page < 128:
            raise ValueError("invalid Controller Pak page chain")
        seen.add(page)
        payload.extend(pak[page * 256:(page + 1) * 256])
        page = struct.unpack_from(">H", pak, 256 + page * 2)[0]
    length = int(size)
    if len(seen) != int(pages) or len(seen) != (length + 255) // 256 or length < 24:
        raise ValueError("note length differs from its allocation")
    if (payload[:8] != b"MR64SV05" or struct.unpack_from(">I", payload, 8)[0] != length
            or struct.unpack_from(">I", payload, 20)[0] != int(generation)
            or zlib.crc32(payload[:length]) != int(crc, 16)):
        raise ValueError("stored snapshot differs from the cartridge receipts")
    return dict(slot=slot, generation=int(generation), bytes=length, pages=len(seen), crc=crc,
                restored_stage_seconds=saved[1])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("first_log", "cold_log", "memory"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    print(json.dumps(check(args.first_log, args.cold_log, args.memory), indent=2))
