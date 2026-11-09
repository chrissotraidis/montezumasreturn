#!/usr/bin/env python3
"""Decode every retail Smacker clip through the native Win32 adapter."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import re
import subprocess

from inventory_inputs import EXTRACTION, ROOT, digest

SUMMARY = re.compile(r"^Smacker (\d+)/(\d+) frames \((\d+)x(\d+)\), "
                     r"index/RGB FNV-1a ([0-9a-f]+), (\d+) PCM bytes queued$", re.MULTILINE)


def run_clip(clip, binary, output):
    log = output / f"{clip.stem}.log"
    with log.open("xb") as stream:
        result = subprocess.run([str(binary)], cwd=ROOT,
                                env=dict(os.environ, RECOMP_TEST_SMACKER=str(clip)),
                                stdout=stream, stderr=subprocess.STDOUT, timeout=90)
    summary = SUMMARY.search(log.read_text(errors="replace"))
    data = {"name": clip.name, "sha256": digest(clip), "status": result.returncode}
    if summary:
        decoded, expected, width, height, pixels, pcm = summary.groups()
        data.update(decoded=int(decoded), expected=int(expected), width=int(width),
                    height=int(height), pixels_fnv=pixels, pcm_queued=int(pcm))
    data["passed"] = bool(summary and not result.returncode and decoded == expected)
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="new directory below build/")
    parser.add_argument("--binary", type=Path, default=ROOT / "build/native/recomp/dx_tests")
    args = parser.parse_args()
    output = args.output.resolve()
    if ROOT / "build" not in output.parents:
        parser.error("output must be below the ignored build/ tree")
    try:
        binary = args.binary.resolve(strict=True)
        clips = [p for p in sorted((EXTRACTION / "VIDEO").iterdir()) if p.suffix.lower() == ".smk"]
        if not clips:
            raise ValueError("no disc video files found; build or import the supplied disc first")
        output.mkdir(parents=True)
        with ThreadPoolExecutor(max_workers=4) as pool:
            rows = list(pool.map(lambda clip: run_clip(clip, binary, output), clips))
        report = {"binary_sha256": digest(binary), "clips": rows}
        (output / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        parser.exit(1, f"Video verification failed: {exc}\n")
    passed = sum(row["passed"] for row in rows)
    print(f"{passed}/{len(rows)} retail videos decoded through native Smacker adapter")
    return 0 if passed == len(rows) else 1


if __name__ == "__main__":
    raise SystemExit(main())
