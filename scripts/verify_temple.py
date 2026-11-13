#!/usr/bin/env python3
"""Exercise the original Temple through the native ARM64 headless host."""
import argparse
import csv
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys

from inventory_inputs import EXTRACTION, ROOT

# The original movement keys are arrow keys and Left Control for jump.
# The input script runs on the host clock. Allow for startup as well as the
# guest's 12-second settling window before sending the first turn.
INPUT = """\
wait 15500
key RIGHT down
wait 400
key RIGHT up
wait 450
key DOWN down
wait 550
key DOWN up
wait 650
key LCONTROL down
wait 160
key LCONTROL up
wait 1800
key ESCAPE down
wait 120
key ESCAPE up
wait 650
key DOWN down
wait 100
key DOWN up
wait 180
key DOWN down
wait 100
key DOWN up
wait 180
key DOWN down
wait 100
key DOWN up
wait 220
key RETURN down
wait 100
key RETURN up
wait 600
key RETURN down
wait 100
key RETURN up
"""


def verify_trace(trace):
    with trace.open() as file:
        rows = [{key: float(value) for key, value in row.items()}
                for row in csv.DictReader(file)]
    if not rows or any(not all(map(math.isfinite, row.values())) for row in rows):
        raise ValueError("expected finite native gameplay telemetry")
    if any(a["tick"] >= b["tick"] for a, b in zip(rows, rows[1:])):
        restarted = True
        boundary = next(i for i in range(1, len(rows)) if rows[i]["tick"] <= rows[i-1]["tick"])
    else:
        restarted = False
        boundary = len(rows)
    original = rows[:boundary]
    if len(original) < 100:
        raise ValueError("too few gameplay updates before restart")
    # Ignore the opening fall and walk the actual sampled game state rather than
    # counting presented frames, since DirectDraw can submit more than one per tick.
    settled = [r for r in original if r["elapsed_ms"] >= 12000]
    if not settled:
        raise ValueError("no gameplay samples after the opening fall")
    turn = max(abs(math.remainder(r["yaw"] - settled[0]["yaw"], math.tau))
               for r in settled)
    planar = max(math.hypot(r["player_x"] - settled[0]["player_x"],
                            r["player_z"] - settled[0]["player_z"]) for r in settled)
    bottom = settled[0]["player_y"]
    jump = 0
    for row in settled:
        bottom = min(bottom, row["player_y"])
        jump = max(jump, row["player_y"] - bottom)
    print(f"{len(rows)} original ticks; turn {turn:.3f} rad; "
          f"planar movement {planar:.3f}; rise after settling {jump:.3f}; "
          f"tick reset {'yes' if restarted else 'no'}")
    if turn < 0.1 or planar < 0.35 or jump < 0.3:
        raise ValueError("did not observe the expected turn, movement and jump")
    # A reload can preserve the run's tick counter. Treat a return to the
    # original high spawn after the movement segment as independent evidence.
    respawn = any(r["player_y"] > rows[0]["player_y"] - 5
                  for r in rows if r["elapsed_ms"] >= 17000)
    if not restarted and not respawn:
        raise ValueError("restart did not return the player to the original Temple spawn")
    if respawn:
        print("Restart returned to Temple's opening spawn.")


def verify_timing(trace):
    # Sample steady live gameplay before the scripted movement, excluding
    # initialization and the first tick's carried-over delta.
    with trace.open() as file:
        rows = [r for r in csv.DictReader(file) if 1000 <= int(r["elapsed_ms"]) <= 5500]
    if len(rows) < 2:
        raise ValueError("too few samples to verify live timing")
    first, last = rows[0], rows[-1]
    wall = (int(last["elapsed_ms"]) - int(first["elapsed_ms"])) / 1000
    stage = float(last["stage_seconds"]) - float(first["stage_seconds"])
    updates = (int(last["tick"]) - int(first["tick"])) / wall
    print(f"Live clock: {stage:.3f} game seconds in {wall:.3f} wall seconds, "
          f"{updates:.1f} updates/s")
    if not 0.90 <= stage / wall <= 1.10 or not 0 < updates <= 61:
        raise ValueError("live gameplay timing drifted or exceeded its update limit")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="new directory below build/")
    args = parser.parse_args()
    output = args.output.resolve()
    if ROOT / "build" not in output.parents:
        parser.error("output must be below the ignored build/ tree")
    try:
        output.mkdir(parents=True)
        play = output / "data"
        shutil.copytree(EXTRACTION / "DATA", play)
        # Use the disc's own FMV-off configuration for this timed diagnostic.
        shutil.copyfile(play / "lowmem.cfg", play / "Monte.cfg")
        script = output / "inputs.txt"
        script.write_text(INPUT)
        trace = output / "ticks.csv"
        campaign = output / "campaign.csv"
        env = dict(
            os.environ, RECOMP_EXE=str(play / "wmonte.exe"),
            RECOMP_PROFILE_DIR=str(output / "profile"), RECOMP_GUEST_ARGS="-wt1.wpr t1",
            RECOMP_INPUT_SCRIPT=str(script), MONTE_GAMEPLAY_TRACE=str(trace),
            MONTE_CAMPAIGN_TRACE=str(campaign),
            RECOMP_MAX_SECONDS="26", RECOMP_MAX_FRAMES="70000", RECOMP_FRAME_EVERY="600",
            RECOMP_FRAMES=str(output), RECOMP_HOST_AUDIO_CAPTURE=str(output / "audio.wav"),
            RECOMP_OBSERVE=str(output / "edges.tsv"), RECOMP_NO_MODS="1",
        )
        env.pop("RECOMP_PIN_CLOCK", None)
        log = output / "run.log"
        with log.open("xb") as file:
            result = subprocess.run([
                sys.executable, str(ROOT / "scripts/run_native.py"), "--binary",
                str(ROOT / "build/native/recomp/recomp_headless"),
            ], cwd=ROOT, env=env, stdout=file, stderr=subprocess.STDOUT, timeout=50)
        verify_trace(trace)
        verify_timing(campaign)
        if result.returncode:
            report = log.read_text(errors="replace")
            # WM_CLOSE is handled by the retail WinMain as ExitProcess(2).
            # The upstream headless host reflects that as host status 3.
            expected_close = (result.returncode == 3
                              and "stopped:            guest called ExitProcess" in report
                              and "guest exit code:    2" in report
                              and "undeliverable calls: none" in report)
            if not expected_close:
                raise ValueError(f"native host exited {result.returncode}; see {log}")
            print("Original guest processed WM_CLOSE and exited with its retail status 2.")
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        parser.exit(1, f"Temple verification failed: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
