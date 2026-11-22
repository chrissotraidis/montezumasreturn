#!/usr/bin/env python3
"""Audit the whole disc's distinct PCM effects against the cartridge budget.

Only a private size audit; does not implement or enter another level.
"""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from src.formats.wpr import WprArchive
from mr64effects import EFFECTS_BUDGET_BYTES, convert_sample, sha
from mr64music import music_tools


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory",type=Path)
    args=parser.parse_args()
    tools=music_tools()
    sources={}; occurrences=0
    for path in sorted(args.directory.glob("*.wpr")):
        archive=WprArchive.open(path)
        for entry in archive.entries:
            if not entry.name.endswith(".WAV"):
                continue
            occurrences+=1
            source=archive.read(entry.name); key=sha(source)
            if key not in sources:
                _,report=convert_sample(source,entry.name,False,tools)
                report["occurrences"]=[];sources[key]=report
            sources[key]["occurrences"].append(f"{path.name}/{entry.name}")
    total=sum(row["wav64_bytes"] for row in sources.values())
    report=dict(passed=total<=EFFECTS_BUDGET_BYTES,occurrences=occurrences,distinct_inputs=len(sources),
                streamed_bytes=total,budget_bytes=EFFECTS_BUDGET_BYTES,samples=list(sources.values()))
    print(json.dumps(report,indent=2))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
