#!/usr/bin/env python3
"""Send keyboard and mouse SDL events to the normal Apple app in live Temple."""

import argparse
import json
import math
import os
from pathlib import Path
import signal
import subprocess
import time

from inventory_inputs import DISC_SHA256, ROOT, digest
from ios_crash_symbols import uuid_for
from verify_ios_gamepad import BUNDLE, Run, position, scans, sim, tick


class MacRun(Run):
    def start(self):
        self.driver = self.output / "apple-pointer"
        subprocess.run(["xcrun", "swiftc", ROOT / "scripts/fixtures/apple_pointer.swift",
                        "-o", self.driver], check=True, timeout=120)
        binary = ROOT / "build/native/MontezumaReturn.app/Contents/MacOS/MontezumaReturn"
        self.identity = {"app_uuid": uuid_for(binary), "app_sha256": digest(binary),
                         "disc_sha256": DISC_SHA256}
        profile = self.output / "profile"
        profile.mkdir()
        env = dict(os.environ, RECOMP_PROFILE_DIR=str(profile), RECOMP_MAX_SECONDS="120",
                   MONTE_CAMPAIGN_TRACE=str(self.trace), RECOMP_GUEST_ARGS="-wt1.wpr t1")
        with (self.output / "out.log").open("w") as out, self.stderr.open("w") as err:
            self.launcher = subprocess.Popen(["python3", ROOT / "scripts/run_native.py"],
                                             stdout=out, stderr=err, env=env)
        end = time.monotonic() + 20
        while time.monotonic() < end and self.launcher.poll() is None:
            for row in subprocess.check_output(["ps", "-axo", "pid=,ppid=,comm="],
                                               text=True).splitlines():
                fields = row.split(maxsplit=2)
                if len(fields) == 3 and fields[1] == str(self.launcher.pid) and fields[2] == str(binary):
                    self.pid = int(fields[0])
                    self.send("focus", "focus")
                    return
            time.sleep(.2)
        raise ValueError(f"Mac game process did not launch; see {self.stderr}")

    def send(self, name, *args):
        with (self.output / (name + ".log")).open("w") as log:
            subprocess.run([self.driver, str(self.pid), *map(str, args)],
                           stdout=log, stderr=log,
                           check=True, timeout=8)

    def close(self):
        if self.pid and self.launcher.poll() is None:
            try:
                os.kill(self.pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
        self.launcher.wait(timeout=15)


def push(run, name, fields, assignments, send="SDL_PushEvent(&event)"):
    # LLDB has the type of SDL_Event from the app's debug info, but may not
    # import the SDL enum constants. Mirror the pinned SDL3 event layout here.
    run.debug(name, "([](){ SDL_Event event{}; "
              "struct Input { unsigned type,reserved; unsigned long long timestamp; "
              f"unsigned window,which; {fields} }} input{{}}; "
              "input.window=SDL_GetWindowID(SDL_GetKeyboardFocus()); if (!input.window) return false; "
              f"input.which=7; {assignments}; __builtin_memcpy(&event, &input, sizeof input); "
              f"return {send}; }})()")


def key(run, name, scan, down):
    if isinstance(run, MacRun):
        run.send(name, "key", scan, str(down).lower())
        return
    push(run, name, "unsigned scan,key; unsigned short mod,raw; bool down,repeat;",
         f"input.type={0x300 if down else 0x301}; input.scan={scan}; input.down={str(down).lower()}")


def click(run, name, button, down):
    if isinstance(run, MacRun):
        run.send(name, "button", button, str(down).lower())
        return
    push(run, name, "unsigned char button; bool down; unsigned char clicks,padding; float x,y;",
         f"input.type={0x401 if down else 0x402}; input.button={button}; "
         f"input.down={str(down).lower()}; input.clicks=1; int w,h; "
         "SDL_GetWindowSize(SDL_GetKeyboardFocus(), &w, &h); input.x=w/2; input.y=h*(h>w ? 0.24f : 0.5f)")


def aim(run, name, dx, dy):
    if isinstance(run, MacRun):
        run.send(name, "motion", dx, dy)
        return
    push(run, name, "unsigned state; float x,y,dx,dy;",
         f"input.type=0x400; input.dx={dx}; input.dy={dy}")


def run_input(run):
    start = run.wait(lambda rows: rows[-1] if len(rows) >= 20 else None, "Temple entry", 75)
    key(run, "wasd-forward", 26, True)  # SDL_SCANCODE_W
    moved = run.wait(lambda rows: next((r for r in scans(rows, start, "c8")
                                       if math.dist(position(r), position(start)) > .5), None), "W moves")
    key(run, "wasd-release", 26, False)
    run.neutral(tick(moved))
    if isinstance(run, MacRun):
        run.send("capture-center", "center")
    click(run, "capture-press", 1, True)
    click(run, "capture-release", 1, False)
    run.wait(lambda _: run.log_count("relative mouse capture: ON") > 0, "relative mouse capture")
    if isinstance(run, MacRun):
        # SDL reconciles the cursor warp with Cocoa's first motion event
        # after capture. Let that event settle before measuring a real delta.
        aim(run, "settle-capture-warp", 0, 0)
        time.sleep(.5)
    start_aim = run.rows()[-1]

    def delta(row, axis):
        d = float(row[axis]) - float(start_aim[axis])
        return math.atan2(math.sin(d), math.cos(d))

    aim(run, "mouse-right-and-down", 64 if isinstance(run, MacRun) else 36, 36)
    looked = run.wait(lambda rows: next((r for r in rows if tick(r) > tick(start_aim)
                       and delta(r, "yaw") > .045 and delta(r, "pitch") < -.025), None),
                      "mouse turns right and looks down")
    if looked["active_scans"]:
        raise ValueError("mouse look unexpectedly depended on a held key")
    # A held mouse button and the keyboard alias both own the same original
    # Punch action. Releasing either must leave the other source active.
    click(run, "mouse-punch", 1, True)
    start_punch = run.wait(lambda rows: next(iter(scans(rows, looked, "2a")), None), "mouse punches")
    punch = 225 if isinstance(run, MacRun) else 15  # Mac Left Shift, mobile keyboard L
    key(run, "keyboard-punch", punch, True)
    click(run, "mouse-punch-release", 1, False)
    held = run.rows()[-1]
    run.wait(lambda rows: next(iter(scans(rows, held, "2a")), None), "keyboard keeps punch held")
    key(run, "keyboard-punch-release", punch, False)
    released = run.neutral(tick(held))
    return {"forward_distance": math.dist(position(moved), position(start)),
            "yaw_radians": delta(looked, "yaw"), "pitch_radians": delta(looked, "pitch"),
            "punch_tick": tick(start_punch), "neutral_tick": tick(released)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    platform = parser.add_mutually_exclusive_group(required=True)
    platform.add_argument("--simulator", help="booted test Simulator with an imported disc")
    platform.add_argument("--mac", action="store_true", help="run the rebuilt macOS app")
    parser.add_argument("output", type=Path, help="new directory below build/")
    args = parser.parse_args()
    output = args.output.resolve()
    if ROOT / "build" not in output.parents:
        parser.error("use a new directory below build/")
    run = MacRun(None, output) if args.mac else Run(args.simulator, output)
    try:
        output.mkdir(parents=True)
        run.start()
        report = {**run.identity, "target": args.simulator or "macOS", **run_input(run)}
        if not args.mac:
            run.check_data()
        result = json.dumps(report, indent=2)
        (output / "report.json").write_text(result + "\n")
        print(result)
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        parser.exit(1, f"Apple input: {exc}\n")
    finally:
        if args.mac and hasattr(run, "launcher"):
            run.close()
        elif run.pid is not None:
            sim(args.simulator, "terminate", BUNDLE, check=False)


if __name__ == "__main__":
    main()
