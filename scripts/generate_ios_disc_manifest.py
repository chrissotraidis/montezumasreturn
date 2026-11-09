#!/usr/bin/env python3
"""Generate the private iOS validation table from the audited disc manifest."""

import argparse
import json
from pathlib import Path, PurePosixPath
import re

from inventory_inputs import DISC_SHA256, EXE_SHA256


def generate(manifest, output):
    audited = json.loads(manifest.read_text())
    files = audited["files"]
    if (audited["disc_sha256"] != DISC_SHA256 or len(files) != 154 or
            files["DATA/wmonte.exe"]["sha256"] != EXE_SHA256):
        raise ValueError("expected the audited U.S. V1.29W disc manifest")
    directories = set()
    records = []
    for name, info in sorted(files.items()):
        parts = name.split("/")
        if any(not re.fullmatch(r"[a-zA-Z0-9_.!@~+()-]{1,64}", part) or part in (".", "..")
               for part in parts):
            raise ValueError(f"invalid ISO path: {name}")
        size, digest = info["bytes"], info["sha256"]
        if type(size) is not int or not 0 <= size <= 255111168 or not re.fullmatch(r"[a-f0-9]{64}", digest):
            raise ValueError(f"invalid ISO entry: {name}")
        directories.update(str(p) for p in PurePosixPath(name).parents if p != PurePosixPath("."))
        records.append(f'    {{{json.dumps(name)}, {size}u, "{digest}"}},\n')
    header = ("// Generated from the local audited disc. Do not commit.\n"
              "constexpr const char *disc_directories[] = {\n"
              + "".join(f"    {json.dumps(d)},\n" for d in sorted(directories))
              + "};\nconstexpr DiscFile disc_files[] = {\n" + "".join(records) + "};\n")
    if not output.is_file() or output.read_text() != header:
        output.write_text(header)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        generate(args.manifest, args.output)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(1, f"iOS disc manifest: {exc}\n")


if __name__ == "__main__":
    main()
