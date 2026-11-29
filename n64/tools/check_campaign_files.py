"""Verify the embedded DragonFS 2.1 lookup table against the staged campaign."""
import argparse
import json
import struct
from pathlib import Path


def check(staged, filesystem, cartridge):
    expected = {f.relative_to(staged).as_posix(): f for f in staged.rglob("*") if f.is_file()}
    data = filesystem.read_bytes()
    rom = cartridge.read_bytes()
    offset = rom.find(data)
    if offset < 0 or rom[:4] != bytes.fromhex("80371240"):
        raise ValueError("campaign filesystem missing from big-endian cartridge")
    table_size, flags, table = struct.unpack_from(">III", data)
    if flags != 0xffffffff or data[12:25] != b"DragonFS 2.1\0":
        raise ValueError("unexpected filesystem version")
    count, names = struct.unpack_from(">II", data, table)
    if count != len(expected) or table_size != 8 + 16 * count:
        raise ValueError("campaign file count or lookup table size mismatch")
    # File opens use this sorted table; each entry carries its path, size and offset.
    previous = -1
    payload = 0
    for i in range(count):
        path_hash, encoded, start, length = struct.unpack_from(">IIII", data, table + 8 + i * 16)
        begin = names + (encoded & 0xfffff)
        path = data[begin:begin + (encoded >> 20)]
        if not path.endswith(b"\0"):
            raise ValueError("unterminated lookup path")
        name = path[:-1].decode("ascii")
        value = 0
        for byte in path[:-1]:
            value = (31 * value + byte) & 0xffffffff
        if value != path_hash or path_hash < previous:
            raise ValueError(f"invalid lookup hash for {name}")
        previous = path_hash
        source = expected.pop(name, None)
        if source is None or start + length > len(data) or source.read_bytes() != data[start:start + length]:
            raise ValueError(f"campaign asset mismatch for {name}")
        payload += length
    if expected:
        raise ValueError(f"missing campaign assets: {len(expected)}")
    return dict(files=count, payload_bytes=payload, rom_bytes=len(rom), filesystem_offset=offset)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("staged", type=Path)
    parser.add_argument("filesystem", type=Path)
    parser.add_argument("cartridge", type=Path)
    args = parser.parse_args()
    print(json.dumps(check(args.staged, args.filesystem, args.cartridge), indent=2))
