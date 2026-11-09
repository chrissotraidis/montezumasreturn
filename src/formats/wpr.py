"""Bounded reader for the WPR1.00 files on the U.S. retail disc."""


from __future__ import annotations
from dataclasses import dataclass
import hashlib
import os
from pathlib import Path
import re
import struct
import zlib


class WprError(ValueError):
    """An unsupported or corrupt archive."""


MAGIC = b"WPR1.00 "
HEADER_SIZE = 64
RECORD_SIZE = 32
GZIP_HEADER = b"\x1f\x8b\x08\x00\x00\x00\x00\x00\x00\x00"
MAX_ARCHIVE_SIZE = 128 * 1024 * 1024
MAX_ENTRY_SIZE = 64 * 1024 * 1024
MAX_TOTAL_SIZE = 512 * 1024 * 1024
MAX_ENTRIES = 8192
BIT_REVERSE = bytes(int(f"{i:08b}"[::-1], 2) for i in range(256))
NAME_PATTERN = re.compile(rb"[A-Za-z0-9_~!()\-]{1,8}\.[A-Za-z0-9_~!()\-]{1,3}")
RESERVED_NAMES = re.compile(rb"(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])\.", re.IGNORECASE)


@dataclass(frozen=True)
class Entry:
    name: str
    offset: int
    compressed_size: int
    size: int


class WprArchive:
    """One table of flat DOS filenames followed by exact gzip member ranges."""

    def __init__(self, data: bytes):
        if len(data) > MAX_ARCHIVE_SIZE:
            raise WprError("archive exceeds input limit")
        if len(data) < HEADER_SIZE or not data.startswith(MAGIC):
            raise WprError("expected a WPR1.00 header")

        records = []
        used = set()
        pos = HEADER_SIZE
        total = 0
        while not data.startswith(GZIP_HEADER, pos):
            if len(records) >= MAX_ENTRIES:
                raise WprError("entry count exceeds limit")
            if pos + RECORD_SIZE > len(data):
                raise WprError("missing gzip stream or truncated table record")
            row = data[pos:pos + RECORD_SIZE][::-1].translate(BIT_REVERSE)
            row = bytes(byte ^ index ^ 0x52 for index, byte in enumerate(row))
            name, sep, _ = row[:16].partition(b"\x00")
            if not sep or not NAME_PATTERN.fullmatch(name) or RESERVED_NAMES.match(name):
                raise WprError(f"invalid flat entry name at table offset {pos:#x}: {name!r}")
            canonical = name.decode("ascii").upper()
            if canonical in used:
                raise WprError(f"duplicate case-insensitive entry: {canonical}")
            used.add(canonical)
            compressed_size, size = struct.unpack_from("<II", row, 20)
            if compressed_size < 20:
                raise WprError(f"{canonical}: gzip member is too small")
            total += size
            if size > MAX_ENTRY_SIZE or total > MAX_TOTAL_SIZE:
                raise WprError(f"{canonical}: decoded size exceeds limit")
            records.append((canonical, compressed_size, size))
            pos += RECORD_SIZE

        if not records:
            raise WprError("empty table")
        entries = {}
        for name, compressed_size, size in records:
            end = pos + compressed_size
            if end > len(data) or not data.startswith(GZIP_HEADER, pos):
                raise WprError(f"{name}: invalid gzip member range")
            if struct.unpack_from("<I", data, end - 4)[0] != size:
                raise WprError(f"{name}: gzip trailer size disagrees with table")
            entries[name] = Entry(name, pos, compressed_size, size)
            pos = end
        if pos != len(data):
            raise WprError("trailing bytes after the last gzip member")
        self._entries = entries
        self._data = data

    @classmethod
    def open(cls, path: Path):
        with path.open("rb") as file:
            return cls(file.read(MAX_ARCHIVE_SIZE + 1))

    @property
    def entries(self) -> tuple[Entry, ...]:
        return tuple(self._entries.values())

    def read(self, name: str) -> bytes:
        entry = self._entries[name.upper()]
        inflater = zlib.decompressobj(31)
        try:
            payload = inflater.decompress(
                memoryview(self._data)[entry.offset:entry.offset + entry.compressed_size],
                entry.size + 1,
            )
        except zlib.error as exc:
            raise WprError(f"{entry.name}: gzip decompression failed: {exc}") from exc
        if (len(payload) != entry.size or not inflater.eof
                or inflater.unused_data or inflater.unconsumed_tail):
            raise WprError(f"{entry.name}: gzip output does not match the indexed member")
        return payload.translate(BIT_REVERSE)

    def manifest(self, *, verify: bool = False) -> dict:
        records = []
        for entry in self.entries:
            record = {
                "name": entry.name,
                "offset": entry.offset,
                "size": entry.size,
                "compressed_size": entry.compressed_size,
            }
            if verify:
                record["sha256"] = hashlib.sha256(self.read(entry.name)).hexdigest()
            records.append(record)
        return {"archive_sha256": hashlib.sha256(self._data).hexdigest(), "entries": records}

    def extract(self, destination: Path) -> None:
        """Extract to a new directory. Existing paths are never overwritten."""
        destination.mkdir(mode=0o700)
        dirfd = os.open(destination, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            for entry in self.entries:
                payload = self.read(entry.name)
                fd = os.open(
                    entry.name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                    0o600, dir_fd=dirfd,
                )
                with os.fdopen(fd, "wb") as output:
                    output.write(payload)
        finally:
            os.close(dirfd)
