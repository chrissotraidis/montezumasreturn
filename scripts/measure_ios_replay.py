#!/usr/bin/env python3
"""Measure the installed iOS Simulator app playing its original Aztec Circus replay."""

import argparse
import csv
import json
import math
import os
from pathlib import Path
import re
import shutil
import statistics
import subprocess
import tempfile
import time

from audit_replay import inspect
from inventory_inputs import DISC_SHA256, EXTRACTION, ROOT, digest, verify_imported_disc
from ios_crash_symbols import uuid_for
from smoke_ios_levels import BUNDLE, profiles, running, sim, write_json


GUEST_ARGS = "-wflingy.wpr -pflingy.rec flingy"
CAP_SECONDS = 340


def load_csv(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def measure(output, recording):
    replay = []
    for row in load_csv(output / "campaign.csv"):
        if row["level"] != "flingy" or row["replay"] != "1" or int(row["tick"]) != len(replay) + 1:
            break
        replay.append(row)
    if len(replay) != recording["frames"]:
        raise ValueError(f"original replay ended after {len(replay)}/{recording['frames']} ticks")

    wall_s = int(replay[-1]["elapsed_ms"]) / 1000
    stage_s = float(replay[-1]["stage_seconds"])
    if not math.isclose(stage_s, recording["recorded_seconds"], abs_tol=0.02):
        raise ValueError("the original stage clock disagrees with the recording")
    all_frames = load_csv(output / "presentation.csv")
    if len(all_frames) < 2:
        raise ValueError("expected an advancing renderer completion trace")
    origin = float(all_frames[0]["presented_s"])
    # The guest and renderer traces have separate time origins. Report the
    # whole windowed run, including transitions into and out of the replay.
    render_times = [float(f["presented_s"]) - origin for f in all_frames]
    completion_gaps = [(b - a) * 1000 for a, b in zip(render_times, render_times[1:])]
    if render_times[-1] <= 0 or any(x < 0 for x in completion_gaps):
        raise ValueError("expected an advancing renderer completion trace")
    resources = load_csv(output / "resources.csv")
    # Process sampling begins at launch. Use a conservative window after
    # startup and stop before the end of the first replay.
    steady = [r for r in resources if 30 <= float(r["elapsed_s"]) <= wall_s]
    if len(steady) < 2:
        raise ValueError("no steady-state process resource samples")
    rss = [int(r["rss_kib"]) / 1024 for r in steady]
    log = (output / "stdout.log").read_text(errors="replace")
    audio = re.findall(r"audio sink: (\d+) pulls, (\d+) late .*?, (\d+) starved", log)
    if not audio or "stopped:            guest called ExitProcess" not in log:
        raise ValueError("the app did not report its live audio and a clean guest shutdown")
    pulls, late, starved = map(int, audio[-1])
    errors = (output / "stderr.log").read_text(errors="replace")
    result = {
        "replay": {"ticks": len(replay), "wall_seconds": wall_s,
                   "game_seconds": stage_s,
                   "rooms": list(dict.fromkeys(r["room"] for r in replay)),
                   "finish_score": int(replay[-1]["score"])},
        "renderer_whole_run": {
            "completions": len(all_frames), "non_repeat": sum(f["repeat"] == "0" for f in all_frames),
            "seconds": render_times[-1], "gap_p50_ms": statistics.median(completion_gaps),
            "gap_p95_ms": sorted(completion_gaps)[math.ceil(0.95 * len(completion_gaps)) - 1],
            "gap_max_ms": max(completion_gaps),
            "display_acknowledgements": sum(f["display_ack"] == "1" for f in all_frames),
            "presenter_faults": errors.count("presenter: FAULT:"),
        },
        "process_during_replay": {"samples": len(steady), "rss_first_mib": rss[0],
                                  "rss_last_mib": rss[-1], "rss_min_mib": min(rss),
                                  "rss_max_mib": max(rss),
                                  "cpu_median_percent": statistics.median(float(r["cpu_percent"]) for r in steady)},
        "live_audio": {"pulls": pulls, "late": late, "starved": starved},
    }
    if len(rss) >= 10:
        result["process_during_replay"]["rss_last_five_minus_first_five_mib"] = (
            statistics.median(rss[-5:]) - statistics.median(rss[:5])
        )
    return result


def run(udid, output, scratch):
    if running(udid) is not None:
        raise ValueError("close the game on the test simulator before starting")
    env = {key: value for key, value in os.environ.items() if not key.startswith("SIMCTL_CHILD_")}
    env.update(SIMCTL_CHILD_MONTE_CAMPAIGN_TRACE=str(scratch / "campaign.csv"),
               SIMCTL_CHILD_RECOMP_FRAME_TIMINGS=str(scratch / "presentation.csv"),
               SIMCTL_CHILD_RECOMP_GUEST_ARGS=GUEST_ARGS,
               SIMCTL_CHILD_RECOMP_MAX_SECONDS=str(CAP_SECONDS))
    result = sim(udid, "launch", BUNDLE, options=(f"--stdout={output / 'stdout.log'}",
                 f"--stderr={output / 'stderr.log'}"), env=env)
    pid = int(result.stdout.split()[-1])
    (output / "process.txt").write_text(result.stdout)
    print(result.stdout.strip(), flush=True)
    start = time.monotonic()
    try:
        with (output / "resources.csv").open("w", newline="", buffering=1) as f:
            writer = csv.writer(f)
            writer.writerow(("elapsed_s", "rss_kib", "cpu_percent"))
            while True:
                elapsed = time.monotonic() - start
                if elapsed >= CAP_SECONDS + 45:
                    raise ValueError("the original app exceeded the wall-clock cap")
                sample = subprocess.run(["ps", "-p", str(pid), "-o", "rss=,%cpu="],
                                        capture_output=True, text=True, check=False)
                if not sample.stdout.strip():
                    if running(udid) == pid:
                        raise ValueError("could not sample the running simulator app")
                    break
                fields = sample.stdout.split()
                if len(fields) != 2:
                    raise ValueError("expected a single process resource sample")
                writer.writerow((round(elapsed, 3), *fields))
                time.sleep(5)
    finally:
        if running(udid) == pid:
            sim(udid, "terminate", BUNDLE, check=False)
        for name in ("campaign.csv", "presentation.csv"):
            if (scratch / name).is_file():
                shutil.copyfile(scratch / name, output / name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("udid", help="booted simulator UUID with the pinned ISO imported")
    parser.add_argument("output", type=Path, help="new evidence directory below build/mobile/")
    args = parser.parse_args()
    output = args.output.resolve()
    if ROOT / "build/mobile" not in output.parents:
        parser.error("output must be below build/mobile/")
    try:
        container = Path(sim(args.udid, "get_app_container", BUNDLE, "data").stdout.strip())
        app = Path(sim(args.udid, "get_app_container", BUNDLE, "app").stdout.strip()) / "MontezumaReturn"
        support = container / "Library/Application Support/MontezumaReturn"
        disc = verify_imported_disc(support / "Disc")
        saved = profiles(support / "Profile")
        recording = inspect(EXTRACTION / "DATA/flingy.rec")
        output.mkdir(parents=True)
        with tempfile.TemporaryDirectory(prefix="monte-replay-", dir=container / "tmp") as tmp:
            run(args.udid, output, Path(tmp))
        if profiles(support / "Profile") != saved:
            raise ValueError("the replay changed an existing profile")
        verify_imported_disc(support / "Disc")
        report = measure(output, recording)
        report.update(simulator=args.udid, app_uuid=uuid_for(app), app_sha256=digest(app),
                      disc_sha256=DISC_SHA256, disc_files_verified=len(disc),
                      recording_sha256=recording["sha256"], recorded_seconds=recording["recorded_seconds"])
        write_json(output / "report.json", report)
        print(json.dumps(report, indent=2))
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"Simulator replay performance: {exc}\n")


if __name__ == "__main__":
    main()
