#!/usr/bin/env python3
"""List, validate or extract a locally supplied game archive."""

import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.formats.wpr import WprArchive, WprError


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("list", help="print table metadata as JSON")
    actions.add_parser("verify", help="decode every entry and print SHA-256 hashes as JSON")
    unpack = actions.add_parser("extract", help="decode entries into a new directory")
    unpack.add_argument("destination", type=Path)
    args = parser.parse_args()

    try:
        archive = WprArchive.open(args.archive)
        if args.action == "extract":
            archive.extract(args.destination)
        else:
            print(json.dumps(archive.manifest(verify=args.action == "verify"), indent=2))
    except (WprError, OSError) as exc:
        parser.exit(1, f"{parser.prog}: {exc}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
