#!/usr/bin/env python3
"""Verify a normal retail Temple capture against its exact Apple app build."""

import argparse
import csv
import json
import math
from pathlib import Path
import plistlib
import re
import subprocess

from ios_crash_symbols import APP, BUNDLE, uuid_for, xcode


def app_identity(app, platform):
    binary = app / APP
    with (app / "Info.plist").open("rb") as file:
        info = plistlib.load(file)
    sdk = "iPhoneOS" if platform == "IOS" else "iPhoneSimulator"
    if (info.get("CFBundleIdentifier"), info.get("CFBundleExecutable"),
            info.get("CFBundleSupportedPlatforms")) != (BUNDLE, APP, [sdk]):
        raise ValueError(f"expected the {sdk} app package")
    platforms = re.findall(r"(?m)^\s*platform\s+(\S+)\s*$", xcode("vtool", "-show-build", binary))
    if platforms != [platform] or xcode("lipo", "-archs", binary).split() != ["arm64"]:
        raise ValueError(f"expected the ARM64 {platform} executable")
    if platform == "IOS" and not (app / "embedded.mobileprovision").is_file():
        raise ValueError("expected an app with a device provisioning profile")
    subprocess.run(["codesign", "--verify", "--strict", str(app)], check=True)
    return uuid_for(binary)


def read_csv(path):
    with path.open(newline="") as file:
        return list(csv.DictReader(file))


def gameplay(rows, require_clock=False):
    def live(row):
        return (row["level"] == "t1" and row["room"] == "NGCAVE" and
                row["campaign_enabled"] == "1" and row["level_mode"] == "0" and
                row["state"] == "3" and row["replay"] == "0")

    def pos(row):
        return float(row["player_x"]), float(row["player_z"])

    move = [i for i, row in enumerate(rows)
            if live(row) and "c8" in row["active_scans"].split(":")]
    if len(move) < 10 or move[0] == 0 or move[-1] + 5 > len(rows):
        raise ValueError("expected a held Move input and release in the original Temple")
    first, last = move[0], move[-1]
    if len(move) != last - first + 1 or any(
            row["active_scans"] for row in rows[first - 1:first] + rows[last + 1:last + 5]):
        raise ValueError("the Move input did not stay held or clear after release")
    start = first
    while start and live(rows[start - 1]):
        start -= 1
    end = last + 1
    while end < len(rows) and live(rows[end]):
        end += 1
    ticks = rows[start:end]
    if len(ticks) < 90 or end < last + 5 or any(
            int(b["tick"]) != int(a["tick"]) + 1 for a, b in zip(ticks, ticks[1:])):
        raise ValueError("expected a continuous live Temple session")
    seconds = float(ticks[-1]["stage_seconds"]) - float(ticks[0]["stage_seconds"])
    distance = math.dist(pos(rows[first - 1]), pos(rows[last + 1]))
    if not math.isfinite(seconds) or seconds < 1 or not math.isfinite(distance) or distance < .5:
        raise ValueError("the original Temple clock or player did not advance")
    result = {"room": "NGCAVE", "ticks": len(ticks), "stage_seconds": seconds,
              "move_ticks": len(move), "move_world_units": distance}
    if require_clock:
        uptime = [int(row["host_uptime_ns"]) for row in ticks]
        start_ms = int(ticks[0]["elapsed_ms"])
        if (uptime[0] <= 0 or any(b <= a for a, b in zip(uptime, uptime[1:])) or
                any(abs((stamp - uptime[0]) / 1e6 - (int(row["elapsed_ms"]) - start_ms)) > 100
                    for stamp, row in zip(uptime, ticks))):
            raise ValueError("the live Temple uptime clock is missing or inconsistent")
        result["host_uptime_interval_ns"] = [uptime[0], uptime[-1]]
        result["move_uptime_interval_ns"] = [uptime[first - start], uptime[last + 4 - start]]
    return result


def presentation(rows, interval=None, movement=None):
    def during(frame, bounds):
        start, end = (time / 1e9 for time in bounds)
        return (start <= float(frame["sealed_s"]) <= end and
                start <= float(frame["presented_s"]) <= end)

    window_frames = [row for row in rows if row["repeat"] == "0" and
                     int(row["drawable_w"]) > 0 and int(row["drawable_h"]) > 0]
    if interval is not None:
        window_frames = [row for row in window_frames if during(row, interval)]
    distinct = len({row["frame_id"] for row in window_frames})
    times = [float(row["presented_s"]) for row in window_frames]
    if distinct < 20 or any(not math.isfinite(t) or t <= 0 for t in times):
        where = " during live Temple" if interval is not None else ""
        raise ValueError(f"expected completed original window frames{where}")
    span = max(times) - min(times)
    if span < .25:
        raise ValueError("the window did not keep completing frames")
    result = {"distinct_window_frames": distinct, "completion_span_seconds": span,
              "overlaps_live_temple": interval is not None,
              "display_acknowledgements": sum(row["display_ack"] == "1" for row in window_frames)}
    if movement is not None:
        moving_frames = {row["frame_id"] for row in window_frames if during(row, movement)}
        if not moving_frames:
            raise ValueError("no original window frame completed during the Move and release interval")
        result["move_window_frames"] = len(moving_frames)
    return result


def has_move_touch(log):
    down = claimed = False
    for line in log.splitlines():
        if "[controls] key 82 down" in line:
            down, claimed = True, False
        elif "[controls] key 82 up" in line:
            if down and claimed:
                return True
            down = False
        elif down and "[controls] touch " in line and " claimed layout " in line:
            claimed = True
    return False


def audit(capture, app, run_id, allow_simulator, console):
    session = json.loads((capture / "session.json").read_text(encoding="utf-8"))
    if (session["bundle_id"], session["run_id"]) != (BUNDLE, run_id):
        raise ValueError("capture metadata does not match the requested app and run ID")
    platform = session["platform"]
    if platform != "IOS" and not (allow_simulator and platform == "IOSSIMULATOR"):
        raise ValueError("expected physical-device evidence; Simulator capture is separate")
    schema = session["schema"]
    if schema != 2 and not (schema == 1 and platform == "IOSSIMULATOR"):
        raise ValueError("expected a capture with the shared gameplay and presentation clock")
    if not re.fullmatch(r"(iPhone|iPad)\d+,\d+", session["hardware_model"]) or not re.fullmatch(
            r"\d+(?:\.\d+){0,2}", session["os_version"]):
        raise ValueError("missing a valid iPhone or iPad model and system version")
    if app_identity(app, platform) != session["app_uuid"]:
        raise ValueError("capture executable UUID does not match this package")
    if console is not None:
        log = console.read_text(errors="replace")
        if "presenter: FAULT:" in log:
            raise ValueError("the console recorded a presenter fault")
        if not has_move_touch(log):
            raise ValueError("the console did not record the Move touch and release")
    live = gameplay(read_csv(capture / "campaign.csv"), require_clock=schema == 2)
    return {"session": session, "gameplay": live,
            "presentation": presentation(read_csv(capture / "presentation.csv"),
                                         live.get("host_uptime_interval_ns"),
                                         live.get("move_uptime_interval_ns")),
            "checked_console": console is not None}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("capture", type=Path)
    parser.add_argument("--app", type=Path, required=True, help="exact tested .app")
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--console", type=Path, help="optional private process console log")
    parser.add_argument("--allow-simulator", action="store_true",
                        help="test the workflow without claiming physical-device evidence")
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,48}", args.run_id):
        parser.error("expected a capture run ID")
    try:
        print(json.dumps(audit(args.capture, args.app, args.run_id, args.allow_simulator,
                               args.console), indent=2))
    except (KeyError, OSError, TypeError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"iOS device probe: {error}\n")
