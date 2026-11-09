#!/usr/bin/env python3
"""Check original level entry and raw frames on an isolated iOS Simulator."""

import argparse
import csv
import json
import os
from pathlib import Path
import shutil
import subprocess
import time

from inventory_inputs import DISC_SHA256, EXTRACTION, ROOT
from smoke_native_levels import parse_campaign, render_metadata


BUNDLE = "local.montezumas-return.native"


def sim(udid, action, *args, options=(), env=None, check=True):
    return subprocess.run(["xcrun", "simctl", action, *options, udid, *map(str, args)],
                          env=env, check=check, capture_output=True, text=True)


def gameplay(trace, level):
    if not trace.is_file():
        return []
    with trace.open(newline="") as file:
        return [r for r in csv.DictReader(file) if r.get("level", "").lower() == level.lower()
                and r.get("replay") == "0" and r.get("state") == "3" and r.get("stage_seconds")]


def run_case(udid, temporary, output, level, title, cap):
    output.mkdir()
    temporary.mkdir()
    trace = temporary / "campaign.csv"
    frames = temporary / "frames"
    env = dict(os.environ, SIMCTL_CHILD_MONTE_CAMPAIGN_TRACE=str(trace),
               SIMCTL_CHILD_RECOMP_HOST_DUMP_DIR=str(frames), SIMCTL_CHILD_RECOMP_HOST_DUMP_EVERY="10",
               SIMCTL_CHILD_RECOMP_MAX_SECONDS=str(cap + 10),
               SIMCTL_CHILD_RECOMP_GUEST_ARGS=f"-w{level}.wpr {level}")
    sim(udid, "launch", BUNDLE, options=("--terminate-running-process",
        f"--stdout={output / 'stdout.log'}", f"--stderr={output / 'stderr.log'}"), env=env)
    deadline = time.monotonic() + cap
    try:
        while len(gameplay(trace, level)) < 8 and time.monotonic() < deadline:
            time.sleep(0.2)
        if len(gameplay(trace, level)) < 8:
            raise ValueError(f"no original gameplay in {level}; see {output}")
        entry_frames = set(frames.glob("present_*.ppm"))
        captures = {}
        while time.monotonic() < deadline:
            for file in sorted(set(frames.glob("present_*.ppm")) - entry_frames):
                if file in captures:
                    continue
                try:
                    captures[file] = render_metadata(file)
                except ValueError:
                    continue  # a frame can still be writing
            distinct = {r["sha256"] for r in captures.values() if r["colors"] >= 24}
            if len(distinct) >= 2 and len(gameplay(trace, level)) >= 40:
                break
            time.sleep(0.2)
        else:
            raise ValueError(f"no two distinct frames in original {level} gameplay; see {output}")
        rows = gameplay(trace, level)
        first, last = rows[0], rows[-1]
        if (int(first["tick"]) != 1 or int(last["tick"]) < 40
                or float(last["stage_seconds"]) <= float(first["stage_seconds"])):
            raise ValueError(f"original game clock did not advance in {level}")
        kept = {}
        for file, details in captures.items():
            if details["colors"] >= 24 and details["sha256"] not in kept:
                shutil.copyfile(file, output / file.name)
                kept[details["sha256"]] = details
                if len(kept) == 2:
                    break
        shutil.copyfile(trace, output / "campaign.csv")
        return {"level": level, "title": title, "room": first["room"], "tick": int(last["tick"]),
                "frames": list(kept.values())}
    finally:
        sim(udid, "terminate", BUNDLE, check=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("udid", help="UUID of a booted test simulator with the disc imported")
    parser.add_argument("output", type=Path, help="new evidence directory below build/mobile/")
    parser.add_argument("--case", action="append", default=[])
    parser.add_argument("--seconds", type=int, default=32, help="wall-clock cap per stage")
    args = parser.parse_args()
    output = args.output.resolve()
    if ROOT / "build/mobile" not in output.parents or args.seconds < 1:
        parser.error("use a new output below build/mobile/ and a positive cap")
    try:
        container = Path(sim(args.udid, "get_app_container", BUNDLE, "data").stdout.strip())
        support = container / "Library/Application Support/MontezumaReturn"
        if (support / "Disc/.montezuma-disc").read_text().strip() != DISC_SHA256:
            raise ValueError("import the pinned disc through the app first")
        cases = [(name, label) for level, title, bonus in parse_campaign(EXTRACTION / "DATA/monte.ga0")
                 for name, label in ((level, title), (bonus, f"{title} — Bonus"))]
        requested = {name.lower() for name in args.case}
        if requested - {name.lower() for name, _ in cases}:
            raise ValueError("unknown level in --case")
        output.mkdir(parents=True)
        scratch = container / "Library/Caches/MontezumaSmoke" / output.name
        scratch.mkdir(parents=True)
        results = []
        for name, label in cases:
            if not requested or name.lower() in requested:
                result = run_case(args.udid, scratch / name, output / name, name, label, args.seconds)
                results.append(result)
                print(f"{name}: {result['room']}, {result['tick']} original ticks, two distinct frames", flush=True)
        (output / "report.json").write_text(json.dumps(results, indent=2) + "\n")
    except subprocess.CalledProcessError as error:
        parser.exit(1, f"iOS level smoke: {(error.stderr or '').strip() or error}\n")
    except (OSError, ValueError) as error:
        parser.exit(1, f"iOS level smoke: {error}\n")


if __name__ == "__main__":
    main()
