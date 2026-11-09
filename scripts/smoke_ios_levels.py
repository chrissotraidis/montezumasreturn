#!/usr/bin/env python3
"""Check original level entry and raw frames on an isolated iOS Simulator."""

import argparse
import csv
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import time

from inventory_inputs import DISC_SHA256, EXTRACTION, ROOT, digest, verify_imported_disc
from ios_crash_symbols import uuid_for
from smoke_native_levels import parse_campaign, render_metadata


BUNDLE = "local.montezumas-return.native"


def sim(udid, action, *args, options=(), env=None, check=True):
    return subprocess.run(["xcrun", "simctl", action, *options, udid, *map(str, args)],
                          env=env, check=check, capture_output=True, text=True)


def gameplay(trace, level):
    if not trace.is_file():
        return []
    with trace.open(newline="") as file:
        return [r for r in csv.DictReader(file) if (r.get("level") or "").lower() == level.lower()
                and r.get("replay") == "0" and r.get("state") == "3" and r.get("stage_seconds")]


def running(udid):
    services = sim(udid, "spawn", "launchctl", "list").stdout
    match = re.search(rf"(?m)^(\d+)\s+\d+\s+UIKitApplication:{re.escape(BUNDLE)}\[", services)
    return int(match[1]) if match else None


def profiles(path):
    return {p.name: digest(p) for p in path.glob("*") if p.is_file() and
            (p.suffix.lower() == ".plr" or p.name.lower() == "player.lst")}


def write_json(path, data):
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(data, indent=2) + "\n")
    temporary.replace(path)


def run_case(udid, temporary, output, level, title, cap, no_mods):
    output.mkdir()
    temporary.mkdir()
    trace = temporary / "campaign.csv"
    frames = temporary / "frames"
    env = {key: value for key, value in os.environ.items() if not key.startswith("SIMCTL_CHILD_")}
    env.update(SIMCTL_CHILD_MONTE_CAMPAIGN_TRACE=str(trace), SIMCTL_CHILD_RECOMP_HOST_DUMP_DIR=str(frames),
               SIMCTL_CHILD_RECOMP_HOST_DUMP_EVERY="10", SIMCTL_CHILD_RECOMP_MAX_SECONDS=str(cap + 10),
               SIMCTL_CHILD_RECOMP_GUEST_ARGS=f"-w{level}.wpr {level}")
    if no_mods:
        env["SIMCTL_CHILD_RECOMP_NO_MODS"] = "1"
        env["SIMCTL_CHILD_RECOMP_TRACE_FILES"] = "1"
    if running(udid):
        raise ValueError("close the game on the test simulator before starting")
    launched = sim(udid, "launch", BUNDLE, options=(f"--stdout={output / 'stdout.log'}",
                   f"--stderr={output / 'stderr.log'}"), env=env)
    pid = int(launched.stdout.split()[-1])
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
                "stage_seconds_advanced": float(last["stage_seconds"]) - float(first["stage_seconds"]),
                "pid": pid, "frames": list(kept.values())}
    finally:
        if running(udid) == pid:
            sim(udid, "terminate", BUNDLE, check=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("udid", help="UUID of a booted test simulator with the disc imported")
    parser.add_argument("output", type=Path, help="new evidence directory below build/mobile/")
    parser.add_argument("--case", action="append", default=[])
    parser.add_argument("--seconds", type=int, default=32, help="wall-clock cap per stage")
    parser.add_argument("--no-mods", action="store_true", help="test the private profile without the mod loader")
    args = parser.parse_args()
    output = args.output.resolve()
    if ROOT / "build/mobile" not in output.parents or args.seconds < 1:
        parser.error("use a new output below build/mobile/ and a positive cap")
    try:
        container = Path(sim(args.udid, "get_app_container", BUNDLE, "data").stdout.strip())
        support = container / "Library/Application Support/MontezumaReturn"
        disc = verify_imported_disc(support / "Disc")
        archives = {key.lower(): value for key, value in disc.items()}
        cases = [(name, label) for level, title, bonus in parse_campaign(EXTRACTION / "DATA/monte.ga0")
                 for name, label in ((level, title), (bonus, f"{title} — Bonus"))]
        requested = {name.lower() for name in args.case}
        if requested - {name.lower() for name, _ in cases}:
            raise ValueError("unknown level in --case")
        output.mkdir(parents=True)
        scratch = container / "Library/Caches/MontezumaSmoke"
        scratch.mkdir(parents=True, exist_ok=True)
        devices = json.loads(subprocess.check_output(["xcrun", "simctl", "list", "devices", "booted", "-j"]))
        identity = next(({"runtime": runtime, **item} for runtime, group in devices["devices"].items()
                         for item in group if item["udid"].lower() == args.udid.lower()), None)
        if identity is None:
            raise ValueError("expected a booted simulator UUID")
        executable = Path(sim(args.udid, "get_app_container", BUNDLE, "app").stdout.strip()) / "MontezumaReturn"
        saved = profiles(support / "Profile")
        write_json(output / "run.json", {"device": identity, "app_uuid": uuid_for(executable),
                   "app_sha256": digest(executable), "disc_sha256": DISC_SHA256,
                   "disc_files_verified": len(disc), "profile_files_checked": len(saved),
                   "mods_disabled": args.no_mods})
        results = []
        with tempfile.TemporaryDirectory(prefix="levels-", dir=scratch) as work:
            for name, label in cases:
                if not requested or name.lower() in requested:
                    result = run_case(args.udid, Path(work) / name, output / name, name, label,
                                      args.seconds, args.no_mods)
                    if profiles(support / "Profile") != saved:
                        raise ValueError(f"{name}: level-entry check changed a saved profile")
                    result["archive_sha256"] = archives[f"data/{name.lower()}.wpr"]["sha256"]
                    results.append(result)
                    write_json(output / "progress.json", results)
                    print(f"{name}: {result['room']}, {result['tick']} original ticks, two distinct frames", flush=True)
        verify_imported_disc(support / "Disc")
        write_json(output / "report.json", results)
    except subprocess.CalledProcessError as error:
        parser.exit(1, f"iOS level smoke: {(error.stderr or '').strip() or error}\n")
    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f"iOS level smoke: {error}\n")


if __name__ == "__main__":
    main()
