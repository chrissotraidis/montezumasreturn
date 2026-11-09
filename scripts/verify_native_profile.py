#!/usr/bin/env python3
"""Create and reopen a fresh retail profile using only the native game's menus."""

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

from audit_profile import inspect, read_profile
from inventory_inputs import EXTRACTION, ROOT


TITLE_INPUT = """\
wait 4200
key SPACE down
wait 100
key SPACE up
"""
NEW_PLAYER_INPUT = TITLE_INPUT + """\
wait 1800
key Y down
wait 160
key Y up
wait 400
key RETURN down
wait 150
key RETURN up
"""
PLAYER = "Y_______.plr"


def run_menu(output, data, profile, binary, inputs):
    output.mkdir()
    script = output / "input.txt"
    script.write_text(inputs)
    env = dict(os.environ, RECOMP_EXE=str(data / "wmonte.exe"),
               RECOMP_PROFILE_DIR=str(profile), RECOMP_INPUT_SCRIPT=str(script),
               RECOMP_TRACE_FILES="1", RECOMP_FRAMES=str(output),
               RECOMP_FRAME_EVERY="300", RECOMP_MAX_SECONDS="10", RECOMP_MAX_FRAMES="16000")
    for name in ("RECOMP_GUEST_ARGS", "RECOMP_NO_MODS", "RECOMP_PIN_CLOCK"):
        env.pop(name, None)
    log = output / "run.log"
    with log.open("xb") as file:
        result = subprocess.run([
            sys.executable, str(ROOT / "scripts/run_native.py"), "--binary", str(binary),
        ], cwd=ROOT, env=env, stdout=file, stderr=subprocess.STDOUT, timeout=30)
    report = log.read_text(errors="replace")
    # A timed host close invokes the original WinMain's ExitProcess(2).
    expected_close = (result.returncode == 3 and "guest exit code:    2" in report
                      and "stopped:            guest called ExitProcess" in report)
    if ((result.returncode != 0 and not expected_close)
            or "undeliverable calls: none" not in report
            or "a frame with non-uniform content was presented" not in report):
        raise ValueError(f"native menu run did not complete normally; see {log}")
    return report


def verify(output, binary):
    output.mkdir(parents=True)
    data, profile = output / "data", output / "profile"
    shutil.copytree(EXTRACTION / "DATA", data)
    shutil.copyfile(data / "lowmem.cfg", data / "Monte.cfg")
    run_menu(output / "create", data, profile, binary, NEW_PLAYER_INPUT)
    saved = read_profile(profile / PLAYER)
    fields = inspect(saved)
    if ((profile / "player.lst").read_bytes() != b"Y*\r\n"
            or fields["highest_unlocked_stage_index"] != 0
            or any(row["best_score"] or row["best_time_raw"] or row["best_treasure_percent"]
                   for row in fields["stages"])):
        raise ValueError("new player does not have the expected initial campaign state")
    if (data / PLAYER).exists() or (data / "player.lst").exists():
        raise ValueError("the game wrote the profile to the staged retail data directory")
    report = run_menu(output / "reload", data, profile, binary, TITLE_INPUT)
    for name in ("player.lst", PLAYER):
        if f'file: open "{name}" -> "{profile / name}"' not in report:
            raise ValueError(f"native game did not reopen {name}; see reload/run.log")
    if read_profile(profile / PLAYER) != saved:
        raise ValueError("reopening the profile without playing changed the save")
    result = {"name": "Y", "profile": str(profile / PLAYER),
              "created_from_menu": True, "reopened_from_menu": True,
              "identical_after_reload": True, "initial_state": fields}
    (output / "report.json").write_text(json.dumps(result, indent=2) + "\n")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="new directory below the ignored build/ tree")
    parser.add_argument("--binary", type=Path, default=ROOT / "build/native/recomp/recomp_headless")
    args = parser.parse_args()
    output = args.output.resolve()
    if ROOT / "build" not in output.parents:
        parser.error("output must be below the ignored build/ tree")
    try:
        result = verify(output, args.binary.resolve())
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        parser.exit(1, f"native profile verification: {exc}\n")
    print(f"Created and reopened {result['profile']}; save bytes identical.")


if __name__ == "__main__":
    main()
