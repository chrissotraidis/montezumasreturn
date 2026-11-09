#!/usr/bin/env python3
"""Check Apple crash reporting from the installed iOS Simulator app."""

import argparse
import csv
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import time

from inventory_inputs import ROOT, digest
from ios_crash_symbols import APP, BUNDLE, read_crash, symbolicate, uuid_for
from smoke_ios_levels import sim


def wait_for(check, description, seconds=60):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        found = check()
        if found:
            return found
        time.sleep(.25)
    raise ValueError(f"timed out waiting for {description}")


def profiles(path):
    return {file.name: digest(file) for file in path.iterdir() if file.is_file() and
            (file.suffix.lower() == ".plr" or file.name.lower() == "player.lst")}


def verify(udid, output, fault):
    service = re.compile(rf"(?m)^(\d+)\s+\d+\s+UIKitApplication:{re.escape(BUNDLE)}\[")

    def running():
        return service.search(sim(udid, "spawn", "launchctl", "list").stdout)

    if running():
        raise ValueError("close the game on the test simulator first")
    app = Path(sim(udid, "get_app_container", BUNDLE, "app").stdout.strip())
    data = Path(sim(udid, "get_app_container", BUNDLE, "data").stdout.strip())
    profile = data / "Library/Application Support/MontezumaReturn/Profile"
    saved = profiles(profile)
    uuid = uuid_for(app / APP)
    dylib = output / "crash_fixture.dylib"
    compile_cmd = ["xcrun", "--sdk", "iphonesimulator", "clang", "-arch", "arm64",
                   "-mios-simulator-version-min=17.0", "-dynamiclib", "-g", "-Wall", "-Wextra", "-Werror"]
    if fault == "memory":
        compile_cmd.append("-DMONTE_TEST_MEMORY_FAULT=1")
    subprocess.run(compile_cmd + [str(ROOT / "scripts/fixtures/ios_crash_fixture.c"), "-o", str(dylib)], check=True)
    subprocess.run(["codesign", "--force", "--sign", "-", str(dylib)], check=True)

    trace = output / "campaign.csv"
    stderr = output / "err.log"
    env = {k: v for k, v in os.environ.items() if not k.startswith("SIMCTL_CHILD_")}
    env.update(SIMCTL_CHILD_MONTE_CAMPAIGN_TRACE=str(trace), SIMCTL_CHILD_RECOMP_GUEST_ARGS="-wt1.wpr t1",
               SIMCTL_CHILD_RECOMP_MAX_SECONDS="180")
    launched = sim(udid, "launch", BUNDLE,
                   options=(f"--stdout={output / 'out.log'}", f"--stderr={stderr}"), env=env)
    pid = int(launched.stdout.split()[-1])
    (output / "process.txt").write_text(launched.stdout)

    def temple_tick():
        if trace.is_file():
            with trace.open(newline="") as file:
                rows = [row for row in csv.DictReader(file) if row.get("room") == "NGCAVE" and
                        row["state"] == "3" and row["replay"] == "0"]
            if len(rows) >= 20:
                return int(rows[-1]["tick"])

    def apple_report():
        for path in (Path.home() / "Library/Logs/DiagnosticReports").glob(f"{APP}-*.ips"):
            try:
                header, crash = read_crash(path)
            except (OSError, ValueError):
                continue
            if crash.get("pid") == pid and header.get("slice_uuid", "").lower() == uuid:
                return path, crash

    try:
        before = wait_for(temple_tick, "original Temple gameplay", 75)
        status = running()
        if status is None or int(status[1]) != pid:
            raise ValueError("the expected test process is no longer running")
        with (output / "lldb.log").open("w") as log:
            subprocess.run(["xcrun", "lldb", "--batch", "-p", str(pid), "-o", f'process load "{dylib}"',
                            "-o", "process detach"], stdout=log, stderr=subprocess.STDOUT,
                           check=True, timeout=24)
        path, crash = wait_for(apple_report, "the matching Apple .ips report")
        report_path = output / f"{APP}.ips"
        shutil.copyfile(path, report_path)
        exception = crash["exception"]
        log = stderr.read_text(errors="replace")
        if (not any(image.get("name") == dylib.name for image in crash["usedImages"])
                or "handing the fatal signal back to iOS" not in log or profiles(profile) != saved):
            raise ValueError("the crash was not from the expected app fault or changed a saved profile")
        if fault == "abort" and exception.get("signal") != "SIGABRT":
            raise ValueError("Apple did not record the expected native abort")
        if fault == "memory":
            address = re.search(r"fault address ([0-9a-fA-F]{16})", log)
            if (exception.get("type") != "EXC_BAD_ACCESS" or not address
                    or int(address[1], 16) != exception["rawCodes"][1]):
                raise ValueError("Apple and the guest handler did not report the same fault address")
        resolved = symbolicate(report_path)
        symbols = [f["symbol"] for thread in resolved["threads"] for f in thread["app_frames"]]
        if not any(re.search(r"\.(?:cpp|c|mm):[1-9]\d*\)", s) for s in symbols):
            raise ValueError("no app source lines resolved from the archived dSYM")
        resolved.update(test_pid=pid, original_temple_tick_before_fault=before, profile_files_preserved=len(saved))
        return resolved
    finally:
        status = running()
        if status and int(status[1]) == pid:
            sim(udid, "terminate", BUNDLE, check=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("udid", help="booted test simulator with the latest app and original disc imported")
    parser.add_argument("output", type=Path, help="new directory below build/mobile/")
    parser.add_argument("--fault", choices=("abort", "memory"), default="abort")
    args = parser.parse_args()
    output = args.output.resolve()
    if ROOT / "build/mobile" not in output.parents:
        parser.error("use a new directory below build/mobile/")
    try:
        output.mkdir(parents=True)
        report = verify(args.udid, output, args.fault)
        (output / "report.json").write_text(json.dumps(report, indent=2) + "\n")
        print(f"{report['exception']}: matched {report['build_uuid']} after Temple tick "
              f"{report['original_temple_tick_before_fault']}; resolved app source lines.")
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
        parser.exit(1, f"iOS crash test: {error}\n")


if __name__ == "__main__":
    main()
