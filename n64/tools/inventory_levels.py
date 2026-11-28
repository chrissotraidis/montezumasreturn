#!/usr/bin/env python3
"""Inventory every local WPR level record, including alternates and bonus stages.

The report contains source metadata, not conversion or playability verdicts.
Write it under ignored build/ alongside the eventual runtime evidence.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from src.formats.temple import ResourceError, parse_level
from src.formats.wpr import WprArchive


def inventory(directory):
    archives = []
    for path in sorted(directory.iterdir(), key=lambda p: p.name.lower()):
        if not path.is_file() or path.suffix.lower() != ".wpr":
            continue
        archive = WprArchive.open(path)
        records = sorted(e.name for e in archive.entries if e.name.endswith(".LEV"))
        if not records:
            continue
        default = path.stem.upper() + ".LEV"
        levels = []
        for name in records:
            data = archive.read(name)
            entry = dict(record=name, sha256=hashlib.sha256(data).hexdigest(), default=name == default)
            try:
                unresolved = []
                level = parse_level(data, unresolved_links=unresolved)
                if unresolved:
                    entry["unresolved_links"] = unresolved
                entry.update(rooms=[r.name for r in level.rooms], movies=level.movies, parse_error=None)
            except ResourceError as exc:
                # An unsupported record is still a coverage requirement.
                entry.update(rooms=None, movies=None, parse_error=str(exc))
            levels.append(entry)
        archives.append(dict(archive=path.name, sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                             category="bonus" if path.stem.lower().startswith("bonus") else "campaign",
                             default_record=default if default in records else None,
                             resources=dict(sorted(Counter(Path(e.name).suffix for e in archive.entries).items())),
                             levels=levels))
    if not archives:
        raise ValueError("no level-bearing archives found")
    return dict(schema=1, archives=archives,
                counts=dict(archives=len(archives), records=sum(len(a["levels"]) for a in archives),
                            campaign_archives=sum(a["category"] == "campaign" for a in archives),
                            bonus_archives=sum(a["category"] == "bonus" for a in archives)))


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("data", type=Path)
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    report = inventory(args.data)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    with args.report.open("x") as out:
        json.dump(report, out, indent=2)
        out.write("\n")
    print(json.dumps(report["counts"], sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
