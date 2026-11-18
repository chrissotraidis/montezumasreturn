#!/usr/bin/env python3
"""Decode/compress the disc's distinct XMIDI files to measure the music budget.

This is an audio size audit, not support for playing additional levels.
No converted assets leave the ignored cache directory.
"""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from src.formats.wpr import WprArchive
from mr64music import _sha, convert_track, music_tools


def inventory(directory):
    tools = music_tools()
    sources = {}
    occurrences = 0
    for path in sorted(directory.glob("*.wpr")):
        archive = WprArchive.open(path)
        for entry in archive.entries:
            if not entry.name.endswith(".XMI"):
                continue
            occurrences += 1
            data = archive.read(entry.name)
            key = _sha(data)
            if key not in sources:
                _, report = convert_track(data, entry.name, tools)
                report["occurrences"] = []
                sources[key] = report
            sources[key]["occurrences"].append(f"{path.name}/{entry.name}")
    tracks = list(sources.values())
    total = sum(row["wav64_bytes"] for row in tracks)
    return dict(passed=total <= 20_000_000, occurrences=occurrences, distinct_inputs=len(tracks),
                seconds=sum(row["seconds"] for row in tracks), streamed_bytes=total,
                budget_bytes=20_000_000, clipped_tracks=[row["name"] for row in tracks if row["clipped"]],
                config=tools[0], tracks=tracks)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    result = inventory(args.directory)
    print(json.dumps(result, indent=2))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
