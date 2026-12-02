"""Verify the cartridge startup filesystem and its DragonFS entries against staging."""
import argparse
import json
import struct
from pathlib import Path


def startup_filesystem(rom):
    if rom[:4] != bytes.fromhex("80371240"):
        raise ValueError("expected a big-endian N64 cartridge")
    # libdragon searches 1024 aligned addresses starting at PI offset 0x1000.
    for toc in range(0x1000, 0x5000, 16):
        if rom[toc:toc + 4] == b"TOC0":
            break
    else:
        raise ValueError("cartridge startup table missing")
    if toc + 16 > len(rom):
        raise ValueError("truncated cartridge startup header")
    size, stride, count = struct.unpack_from(">IHH", rom, toc + 8)
    if not (8 < stride < 1024 and count < 1024 and 16 + count * stride <= size <= len(rom) - toc):
        raise ValueError("invalid cartridge startup table bounds")
    for i in range(count):
        entry = toc + 16 + i * stride
        offset, length = struct.unpack_from(">II", rom, entry)
        name, terminator, _ = rom[entry + 8:entry + stride].partition(b"\0")
        if not terminator:
            raise ValueError("unterminated cartridge startup filename")
        if name.endswith(b".dfs"):
            if offset + length > len(rom):
                raise ValueError("startup filesystem extends beyond cartridge")
            return offset, length
    raise ValueError("no startup filesystem in cartridge table")


def read_cartridge(path):
    rom = path.read_bytes()
    # Recognize the byte order by its header, including renamed Android copies.
    stride = {b"\x40\x12\x37\x80": 4, b"\x37\x80\x40\x12": 2}.get(rom[:4])
    if stride is None:
        return rom
    if len(rom) % stride:
        raise ValueError("incomplete byte-swapped cartridge word")
    canonical = bytearray(len(rom))
    for lane in range(stride):
        canonical[lane::stride] = rom[stride - 1 - lane::stride]
    return canonical


def check(staged, filesystem, cartridge):
    expected = {f.relative_to(staged).as_posix(): f for f in staged.rglob("*") if f.is_file()}
    data = filesystem.read_bytes()
    rom = read_cartridge(cartridge)
    offset, length = startup_filesystem(rom)
    if length != len(data) or memoryview(rom)[offset:offset + length] != data:
        raise ValueError("startup filesystem differs from the built DragonFS image")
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
