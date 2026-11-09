#!/usr/bin/env python3
"""Run the six original input recordings through the native macOS engine."""

import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

from audit_replay import inspect
from smoke_native_levels import ROOT, stage_data


ARCHIVES = {
    "bonus5": "Bonus5.wpr",
    "flingy": "flingy.wpr",
    "platterx": "platter.wpr",
    "rec": "rec.wpr",
    "t1": "t1.wpr",
    "unx": "un.wpr",
}
FATAL = re.compile(
    r"recomp_region_missing|call to unknown target|unexpected guest return|"
    r"abort from the runtime|MessageBoxA: \[graceful_exit"
)


def run_case(binary, data, output, case, seconds, pin):
    output.mkdir()
    recording = data / (case + ".rec")
    audit = inspect(recording)
    trace = output / "trace.csv"
    env = dict(os.environ)
    for name in ("RECOMP_INPUT_SCRIPT", "RECOMP_HOST_AUDIO_CAPTURE", "RECOMP_PIN_CLOCK"):
        env.pop(name, None)
    if pin:
        env["RECOMP_PIN_CLOCK"] = "1"
    env.update(
        MONTE_GAMEPLAY_TRACE=str(trace),
        RECOMP_GUEST_ARGS=f"-w{ARCHIVES[case]} -p{recording.name} {case}",
        RECOMP_EXE=str(data / "wmonte.exe"),
        RECOMP_PROFILE_DIR=str(output / "profile"),
        RECOMP_FRAMES=str(output),
        RECOMP_MAX_SECONDS=str(seconds),
        RECOMP_MAX_FRAMES="0",
        RECOMP_FRAME_EVERY="500",
        RECOMP_LOG="1",
        RECOMP_TRACE_FILES="1",
        RECOMP_TRACE_IMPORTS="ExitProcess",
    )
    log = output / "run.log"
    with log.open("xb") as out:
        status = subprocess.run(
            [sys.executable, str(ROOT / "scripts/run_native.py"), "--binary", str(binary)],
            cwd=ROOT, env=env, stdout=out, stderr=subprocess.STDOUT,
        ).returncode
    expected = audit["frames"]
    first_run = 0
    last_ms = None
    next_run = False
    if trace.is_file():
        with trace.open(newline="") as file:
            for row in csv.DictReader(file):
                if not row.get("pitch"):
                    break  # an abort may leave a partial final row
                tick = int(row["tick"])
                if tick != first_run + 1:
                    next_run = tick == 1
                    break
                first_run = tick
                last_ms = int(row["elapsed_ms"])
    text = log.read_text(encoding="latin-1")
    error = next((line for line in text.splitlines() if FATAL.search(line)), None)
    opened = f'file: open "{recording.name}" ->' in text
    archive_opened = f'file: open "{ARCHIVES[case]}" ->'.lower() in text.lower()
    exited = bool(re.search(r"^\[recomp\] ExitProcess\(\d+\)$", text, re.MULTILINE))
    return {
        "recording": recording.name,
        "archive": ARCHIVES[case],
        "recording_sha256": audit["sha256"],
        "recorded_frames": expected,
        "recorded_seconds": audit["recorded_seconds"],
        "first_run_ticks": first_run,
        "first_run_elapsed_ms": last_ms,
        "subsequent_demo_started": next_run,
        "archive_opened": archive_opened,
        "recording_opened": opened,
        "finished_recording": archive_opened and opened and first_run == expected,
        "guest_exit_process": exited,
        "process_status": status,
        "first_runtime_error": error,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="new directory below build/")
    parser.add_argument("--data", type=Path, default=ROOT / "local/retail-us/DATA")
    parser.add_argument("--binary", type=Path, default=ROOT / "build/native/recomp/recomp_headless")
    parser.add_argument("--case", choices=ARCHIVES, action="append")
    parser.add_argument("--seconds", type=int, default=45, help="per-recording wall-clock cap")
    parser.add_argument("--real-clock", action="store_true", help="disable the faster pinned clock")
    args = parser.parse_args()
    output = args.output.resolve()
    if (ROOT / "build") not in output.parents:
        parser.error("output must be below the ignored build/ tree")
    if args.seconds < 1:
        parser.error("--seconds must be positive")

    try:
        output.mkdir(parents=True)
        binary = output / "recomp_headless"
        shutil.copy2(args.binary.resolve(strict=True), binary)
        data = stage_data(args.data.resolve(strict=True), output)
        report = {
            "native_binary_sha256": hashlib.sha256(binary.read_bytes()).hexdigest(),
            "pinned_clock": not args.real_clock,
            "cases": [],
        }
        for case in dict.fromkeys(args.case or ARCHIVES):
            result = run_case(binary, data, output / case, case, args.seconds, not args.real_clock)
            report["cases"].append(result)
            (output / "report.json").write_text(json.dumps(report, indent=2) + "\n")
            print(f"{case}: {result['first_run_ticks']}/{result['recorded_frames']} recorded ticks",
                  flush=True)
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"{parser.prog}: {exc}\n")
    return 0 if all(
        row["finished_recording"] and row["guest_exit_process"] and not row["first_runtime_error"]
        for row in report["cases"]
    ) else 1


if __name__ == "__main__":
    raise SystemExit(main())
