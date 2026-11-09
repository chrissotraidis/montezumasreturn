#!/usr/bin/env python3
"""Report Windows PE and DOS executable metadata without loading or running code."""
import argparse
import hashlib
import json
import re
import struct
import sys
from pathlib import Path


class FormatError(ValueError):
    pass


class Binary:
    def __init__(self, data: bytes):
        self.data = data

    def check(self, at, size):
        if at < 0 or size < 0 or at + size > len(self.data):
            raise FormatError(f"out-of-file range at {at:#x} ({size:#x} bytes)")

    def read(self, at, size):
        self.check(at, size)
        return self.data[at:at + size]

    def unpack(self, fmt, at):
        fmt = "<" + fmt
        self.check(at, struct.calcsize(fmt))
        return struct.unpack_from(fmt, self.data, at)

    def u16(self, at):
        return self.unpack("H", at)[0]

    def u32(self, at):
        return self.unpack("I", at)[0]

    def string(self, at, limit):
        end = self.data.find(b"\0", at, limit)
        if end < 0:
            raise FormatError(f"unterminated string at {at:#x}")
        return self.data[at:end].decode("ascii", errors="backslashreplace")


DIRECTORIES = (
    "export", "import", "resource", "exception", "certificate", "base_relocation",
    "debug", "architecture", "global_ptr", "tls", "load_config", "bound_import",
    "iat", "delay_import", "clr", "reserved",
)
MACHINES = {0x14c: "i386", 0x8664: "x86_64", 0x1c4: "armv7", 0xaa64: "aarch64"}


def pe_report(binary, header):
    machine, count, timestamp, symbols, symbol_count, optional_size, flags = binary.unpack(
        "HHIIIHH", header + 4)
    optional = header + 24
    binary.check(optional, optional_size + count * 40)
    magic = binary.u16(optional)
    if magic == 0x10b:
        directory_offset, pointer_fmt, pointer_size = 96, "I", 4
        image_base_offset = 28
    elif magic == 0x20b:
        directory_offset, pointer_fmt, pointer_size = 112, "Q", 8
        image_base_offset = 24
    else:
        raise FormatError(f"unsupported PE optional-header magic {magic:#x}")
    if optional_size < directory_offset:
        raise FormatError("truncated PE optional header")
    image_base = binary.unpack(pointer_fmt, optional + image_base_offset)[0]
    entry = binary.u32(optional + 16)
    headers_size = binary.u32(optional + 60)
    image_size = binary.u32(optional + 56)
    if not 0 < headers_size <= len(binary.data) or image_size < headers_size:
        raise FormatError("invalid PE header/image size")
    directory_count = binary.u32(optional + directory_offset - 4)
    if directory_count > (optional_size - directory_offset) // 8:
        raise FormatError("truncated PE data directory")
    sections = []
    for n in range(count):
        at = optional + optional_size + n * 40
        name = binary.read(at, 8).split(b"\0", 1)[0].decode("ascii", errors="backslashreplace")
        vs, va, raw_size, raw_at = binary.unpack("IIII", at + 8)
        characteristics = binary.u32(at + 36)
        if raw_size and raw_at:
            binary.check(raw_at, raw_size)
        if va + max(vs, raw_size) > image_size:
            raise FormatError(f"section {name!r} exceeds PE image")
        sections.append({
            "name": name, "rva": va, "virtual_size": vs, "mapped_size": max(vs, raw_size),
            "raw_offset": raw_at, "raw_size": raw_size, "characteristics": characteristics,
            "executable": bool(characteristics & 0x20000000),
            "file_backed": bool(raw_size and raw_at),
        })

    def file_range(rva):
        if 0 <= rva < headers_size:
            return rva, headers_size
        for section in sections:
            delta = rva - section["rva"]
            if section["file_backed"] and 0 <= delta < section["raw_size"]:
                return section["raw_offset"] + delta, section["raw_offset"] + section["raw_size"]
        raise FormatError(f"RVA {rva:#x} is not backed by file data")

    def at_rva(rva, size):
        at, end = file_range(rva)
        if at + size > end:
            raise FormatError(f"RVA {rva:#x} crosses a file-backed range")
        return at

    directories = {}
    for n in range(directory_count):
        rva, size = binary.unpack("II", optional + directory_offset + 8 * n)
        if rva or size:
            name = DIRECTORIES[n] if n < len(DIRECTORIES) else str(n)
            directories[name] = {"file_offset" if name == "certificate" else "rva": rva, "size": size}

    imports = []
    if "import" in directories:
        table = directories["import"]
        descriptors_at = at_rva(table["rva"], table["size"])
        for off in range(0, table["size"] - 19, 20):
            ilt, stamp, chain, name, iat = binary.unpack("IIIII", descriptors_at + off)
            if not (ilt or stamp or chain or name or iat):
                break
            if not name or not iat:
                raise FormatError("invalid PE import descriptor")
            dll = binary.string(*file_range(name))
            symbols_for_dll = []
            start, limit = file_range(ilt or iat)
            for index, at in enumerate(range(start, limit - pointer_size + 1, pointer_size)):
                value = binary.unpack(pointer_fmt, at)[0]
                if not value:
                    break
                symbol = {"iat_rva": iat + index * pointer_size}
                if value & (1 << (8 * pointer_size - 1)):
                    symbol["ordinal"] = value & 0xffff
                else:
                    hint_at = at_rva(value, 2)
                    symbol["hint"] = binary.u16(hint_at)
                    symbol["name"] = binary.string(*file_range(value + 2))
                symbols_for_dll.append(symbol)
            else:
                raise FormatError(f"unterminated import lookup for {dll}")
            imports.append({"dll": dll, "symbols": symbols_for_dll})
        else:
            raise FormatError("unterminated PE import descriptor table")

    exports = []
    if "export" in directories:
        table = directories["export"]
        at = at_rva(table["rva"], 40)
        _, _, _, _, _, ordinal_base, function_count, name_count, funcs, names, ordinals = (
            binary.unpack("IIHHIIIIIII", at)
        )
        func_at = at_rva(funcs, function_count * 4) if function_count else 0
        by_index = {}
        if name_count:
            name_at = at_rva(names, name_count * 4)
            ordinal_at = at_rva(ordinals, name_count * 2)
            for n in range(name_count):
                index = binary.u16(ordinal_at + n * 2)
                if index >= function_count:
                    raise FormatError("export ordinal is out of range")
                by_index.setdefault(index, []).append(binary.string(*file_range(
                    binary.u32(name_at + n * 4))))
        for index in range(function_count):
            rva = binary.u32(func_at + index * 4)
            if not rva:
                continue
            symbol = {"ordinal": ordinal_base + index, "rva": rva, "names": by_index.get(index, [])}
            if table["rva"] <= rva < table["rva"] + table["size"]:
                symbol["forwarder"] = binary.string(*file_range(rva))
            exports.append(symbol)

    relocation_types = {}
    if "base_relocation" in directories:
        table = directories["base_relocation"]
        at = at_rva(table["rva"], table["size"])
        end = at + table["size"]
        while at < end:
            if end - at < 8:
                raise FormatError("truncated PE relocation block")
            page, block_size = binary.unpack("II", at)
            if block_size == 0 and page == 0 and not any(binary.read(at, end - at)):
                break
            if block_size < 8 or block_size % 2 or at + block_size > end:
                raise FormatError("invalid PE relocation block size")
            for offset in range(at + 8, at + block_size, 2):
                kind = str(binary.u16(offset) >> 12)
                relocation_types[kind] = relocation_types.get(kind, 0) + 1
            at += block_size

    return {
        "format": "PE32" if pointer_size == 4 else "PE32+",
        "machine": MACHINES.get(machine, f"{machine:#x}"), "machine_id": machine,
        "image_base": image_base, "entry_rva": entry, "entry_va": image_base + entry,
        "image_size": image_size, "header_size": headers_size, "timestamp": timestamp,
        "coff_characteristics": flags, "coff_symbols_offset": symbols,
        "coff_symbol_count": symbol_count, "subsystem": binary.u16(optional + 68),
        "sections": sections, "directories": directories, "imports": imports, "exports": exports,
        "relocation_entry_counts": relocation_types,
    }


def inspect(path):
    data = path.read_bytes()
    binary = Binary(data)
    report = {"file": str(path), "sha256": hashlib.sha256(data).hexdigest(), "size": len(data)}
    if binary.read(0, 2) != b"MZ":
        raise FormatError("missing DOS MZ header")
    header = binary.u32(0x3c) if len(data) >= 0x40 else 0
    signature = data[header:header + 4] if header >= 0x40 else b""
    if signature == b"PE\0\0":
        report.update(pe_report(binary, header))
    elif signature[:2] in (b"LE", b"LX"):
        binary.check(header, 0x48)
        cpu, os_type = binary.unpack("HH", header + 8)
        report.update({
            "format": signature[:2].decode(), "linear_header_offset": header,
            "cpu_id": cpu, "os_id": os_type, "entry_object": binary.u32(header + 0x18),
            "entry_offset": binary.u32(header + 0x1c), "object_count": binary.u32(header + 0x44),
        })
    elif signature[:2] == b"NE":
        report.update({"format": "NE", "new_header_offset": header})
    else:
        report["format"] = "MZ"
    report["utopia_version_markers"] = sorted({
        s.decode("ascii") for s in re.findall(rb"UTOPIA TECHNOLOGIES, INC\. V[0-9.]+[A-Z]?", data)
    })
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("executables", type=Path, nargs="+")
    args = parser.parse_args()
    try:
        result = [inspect(path) for path in args.executables]
    except (OSError, FormatError) as exc:
        parser.exit(1, f"binary audit: {exc}\n")
    json.dump(result, sys.stdout, indent=2)
    print()


if __name__ == "__main__":
    main()
