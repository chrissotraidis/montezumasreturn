#!/usr/bin/env python3
"""Find relocation-backed stored code pointers absent from an exported x86 map.

Reports candidates for review, not executable entry declarations.
"""

from __future__ import annotations

import argparse
from bisect import bisect_right
from collections import defaultdict
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import re
import struct
import sys

MAX_IMAGE_BYTES = 64 * 1024 * 1024
MAX_MAP_BYTES = 16 * 1024 * 1024
IMAGE_SCN_MEM_EXECUTE = 0x20000000
IMAGE_REL_BASED_HIGHLOW = 3


@dataclass(frozen=True)
class Section:
    name: str
    base: int
    offset: int
    size: int

    def contains(self, address: int, size: int = 1) -> bool:
        return self.base <= address and address + size <= self.base + self.size

    def file_offset(self, address: int) -> int:
        return self.offset + address - self.base


def load_file(path: Path, limit: int) -> bytes:
    with path.open("rb") as source:
        data = source.read(limit + 1)
    if len(data) > limit:
        raise ValueError(f"{path} exceeds {limit} bytes")
    return data


def load_boundaries(data: bytes) -> dict[int, int]:
    lines = data.decode("ascii").splitlines()
    if not lines or lines[0].split("\t") != ["function", "start", "bytes", "lengths"]:
        raise ValueError("expected a Ghidra spans.tsv table")
    lengths = {}
    for line_no, row in enumerate(lines[1:], 2):
        try:
            _, begin, count, encoded = row.split("\t")
            address = int(begin, 16)
            total = int(count)
            steps = [int(value, 16) for value in encoded]
            if not steps or not 0 <= address <= 0xffffffff or 0 in steps or sum(steps) != total:
                raise ValueError("invalid span lengths")
            if address + total > 0x100000000:
                raise ValueError("span overflows the x86 address space")
            for length in steps:
                if address in lengths and lengths[address] != length:
                    raise ValueError(f"conflicting instruction boundaries at {address:#x}")
                lengths[address] = length
                address += length
        except ValueError as exc:
            raise ValueError(f"spans.tsv line {line_no}: {exc}") from exc
    if not lengths:
        raise ValueError("empty instruction map")
    return lengths


def load_dispatch_table(data: bytes) -> set[int]:
    match = re.search(rb"\bconst uint32_t recomp_func_addrs\[\] = \{([^}]*)\};", data)
    if not match:
        raise ValueError("generated table has no recomp_func_addrs array")
    entries = match.group(1).splitlines()
    addresses = set()
    for entry in entries:
        token = re.fullmatch(rb"\s*(0x[0-9a-fA-F]{8})u,\s*", entry)
        if token:
            addresses.add(int(token.group(1), 16))
        elif entry.strip():
            raise ValueError("unexpected syntax in recomp_func_addrs")
    if not addresses:
        raise ValueError("generated dispatch table has no entries")
    return addresses


def addr(value: int) -> str:
    return f"0x{value:08x}"


def audit(exe: bytes, span_bytes: bytes, *, show_covered: bool,
          table_bytes: bytes | None = None) -> dict:
    try:
        from capstone import CS_ARCH_X86, CS_MODE_32, Cs
        from capstone.x86 import X86_OP_IMM, X86_OP_MEM
        from pefile import DIRECTORY_ENTRY, PE, PEFormatError
    except ImportError as exc:
        raise ValueError("install pefile and capstone, or use the local recomp Python environment") from exc

    boundaries = load_boundaries(span_bytes)
    dispatch = load_dispatch_table(table_bytes) if table_bytes is not None else None
    coverage = dispatch if dispatch is not None else boundaries
    ordered = sorted(boundaries)
    try:
        pe = PE(data=exe, fast_load=True)
        if pe.OPTIONAL_HEADER.Magic != 0x10b or pe.FILE_HEADER.Machine != 0x014c:
            raise ValueError("expected an i386 PE32 input")
        pe.parse_data_directories(directories=[DIRECTORY_ENTRY["IMAGE_DIRECTORY_ENTRY_BASERELOC"]])
    except PEFormatError as exc:
        raise ValueError(f"malformed PE: {exc}") from exc
    if not getattr(pe, "DIRECTORY_ENTRY_BASERELOC", None):
        raise ValueError("no PE base relocation directory available")

    base = pe.OPTIONAL_HEADER.ImageBase
    sections = [
        Section(section.Name.partition(b"\0")[0].decode("ascii", errors="replace"),
                base + section.VirtualAddress, section.PointerToRawData, section.SizeOfRawData)
        for section in pe.sections
        if section.Characteristics & IMAGE_SCN_MEM_EXECUTE and section.SizeOfRawData
    ]
    if not sections:
        raise ValueError("no file-backed executable sections")
    for section in sections:
        if section.offset + section.size > len(exe):
            raise ValueError(f"truncated section: {section.name}")

    def containing(address: int, size: int = 1) -> Section | None:
        return next((section for section in sections if section.contains(address, size)), None)

    disassembler = Cs(CS_ARCH_X86, CS_MODE_32)
    disassembler.detail = True
    stores = defaultdict(list)
    seen = set()
    for block in pe.DIRECTORY_ENTRY_BASERELOC:
        for relocation in block.entries:
            if relocation.type != IMAGE_REL_BASED_HIGHLOW:
                continue
            location = base + relocation.rva
            if location in seen:
                continue
            seen.add(location)
            source = containing(location, 4)
            if source is None:
                continue
            offset = source.file_offset(location)
            target, = struct.unpack_from("<I", exe, offset)
            if not containing(target) or (target in coverage and not show_covered):
                continue
            previous = bisect_right(ordered, location) - 1
            if previous < 0:
                continue
            start = ordered[previous]
            length = boundaries[start]
            if not source.contains(start, length) or location + 4 > start + length:
                continue
            start_offset = source.file_offset(start)
            inst = next(disassembler.disasm(exe[start_offset:start_offset + length], start), None)
            if (inst is None or inst.size != length or inst.mnemonic != "mov"
                    or len(inst.operands) != 2 or inst.imm_size != 4
                    or start + inst.imm_offset != location):
                continue
            dest, value = inst.operands
            if (dest.type != X86_OP_MEM or dest.size != 4
                    or value.type != X86_OP_IMM or value.imm != target):
                continue
            stores[target].append({
                "instruction": addr(start),
                "relocation": addr(location),
                "assembly": f"{inst.mnemonic} {inst.op_str}",
            })

    candidates = []
    for address, refs in sorted(stores.items()):
        section = containing(address)
        offset = section.file_offset(address)
        end = min(offset + 24, section.offset + section.size)
        sample = [
            f"{inst.mnemonic} {inst.op_str}".strip()
            for inst in disassembler.disasm(exe[offset:end], address, count=4)
        ]
        idx = bisect_right(ordered, address) - 1
        earlier = ordered[idx] if idx >= 0 else None
        overlaps = earlier is not None and earlier < address < earlier + boundaries[earlier]
        candidates.append({
            "address": addr(address),
            "section": section.name,
            "mapped_instruction_boundary": address in boundaries,
            "explicit_dispatch_entry": address in dispatch if dispatch is not None else None,
            "overlapping_mapped_instruction": addr(earlier) if overlaps else None,
            "starts_with_return": bool(sample and sample[0].split()[0] == "ret"),
            "preview": sample,
            "stores": sorted(refs, key=lambda ref: ref["instruction"]),
        })
    return {
        "image_sha256": hashlib.sha256(exe).hexdigest(),
        "map_sha256": hashlib.sha256(span_bytes).hexdigest(),
        "mapped_boundaries": len(boundaries),
        "coverage_basis": "explicit dispatch entries" if dispatch is not None else "Ghidra boundaries",
        "missing_targets": sum(address not in coverage for address in stores),
        "candidates": candidates,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("executable", type=Path)
    parser.add_argument("spans", type=Path)
    parser.add_argument("--dispatch-table", type=Path, help="optional private generated table.c")
    parser.add_argument("--show-covered", action="store_true")
    args = parser.parse_args()
    try:
        result = audit(
            load_file(args.executable, MAX_IMAGE_BYTES),
            load_file(args.spans, MAX_MAP_BYTES),
            show_covered=args.show_covered,
            table_bytes=(load_file(args.dispatch_table, MAX_MAP_BYTES) if args.dispatch_table else None),
        )
    except (OSError, UnicodeError, ValueError) as exc:
        parser.exit(1, f"{parser.prog}: {exc}\n")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
