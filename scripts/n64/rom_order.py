"""Encode the canonical libdragon cartridge image in little-endian word order."""
import argparse
import os
from pathlib import Path
import tempfile


def little_endian_image(rom: bytes) -> bytes:
    if not rom.startswith(bytes.fromhex("80 37 12 40")):
        raise ValueError("Expected a big-endian .z64 cartridge header")
    if len(rom) < 0x1000 or len(rom) % 4:
        raise ValueError("Expected the boot area and complete 32-bit words")
    image = bytearray(len(rom))
    for offset in range(4):
        image[offset::4] = rom[3 - offset::4]
    return bytes(image)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    encoded = little_endian_image(args.source.read_bytes())
    # A short write or failed close must leave the requested name free for a retry.
    with tempfile.TemporaryDirectory(dir=args.output.parent) as scratch:
        candidate = Path(scratch) / "cartridge.n64"
        candidate.write_bytes(encoded)
        os.link(candidate, args.output)
