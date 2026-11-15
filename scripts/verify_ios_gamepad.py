#!/usr/bin/env python3
"""Drive the installed retail iOS app through an SDL virtual gamepad."""

import argparse
import csv
import json
import math
import os
from pathlib import Path
import re
import subprocess
import time

from inventory_inputs import DISC_SHA256, ROOT, digest, verify_imported_disc
from ios_crash_symbols import uuid_for
from smoke_ios_levels import BUNDLE, profiles, sim


ATTACH = ("([](){ SDL_VirtualJoystickDesc monte_pad{}; monte_pad.version=sizeof(monte_pad); "
          "monte_pad.type=1; monte_pad.naxes=6; monte_pad.nbuttons=15; "
          "return SDL_AttachVirtualJoystick(&monte_pad); })()")


class Run:
    def __init__(self, udid, output):
        self.udid = udid
        self.output = output
        self.trace = output / "campaign.csv"
        self.stderr = output / "err.log"
        self.pid = None
        self.identity = None
        self.support = None
        self.saved = None

    def start(self):
        pattern = rf"(?m)^\d+\s+\d+\s+UIKitApplication:{re.escape(BUNDLE)}\["
        if re.search(pattern, sim(self.udid, "spawn", "launchctl", "list").stdout):
            raise ValueError("close the game on this test simulator before starting")
        data = Path(sim(self.udid, "get_app_container", BUNDLE, "data").stdout.strip())
        self.support = data / "Library/Application Support/MontezumaReturn"
        disc = verify_imported_disc(self.support / "Disc")
        self.saved = profiles(self.support / "Profile")
        binary = Path(sim(self.udid, "get_app_container", BUNDLE, "app").stdout.strip()) / "MontezumaReturn"
        self.identity = {"app_uuid": uuid_for(binary), "app_sha256": digest(binary),
                         "disc_sha256": DISC_SHA256, "disc_files_verified": len(disc)}
        env = {k: v for k, v in os.environ.items() if not k.startswith("SIMCTL_CHILD_")}
        env.update(SIMCTL_CHILD_SDL_JOYSTICK_MFI="0", SIMCTL_CHILD_SDL_JOYSTICK_HIDAPI="0",
                   SIMCTL_CHILD_MONTE_CAMPAIGN_TRACE=str(self.trace),
                   SIMCTL_CHILD_RECOMP_GUEST_ARGS="-wt1.wpr t1", SIMCTL_CHILD_RECOMP_MAX_SECONDS="240")
        launched = sim(self.udid, "launch", BUNDLE,
                       options=(f"--stdout={self.output / 'out.log'}", f"--stderr={self.stderr}"), env=env)
        self.pid = int(launched.stdout.split()[-1])
        (self.output / "process.txt").write_text(launched.stdout)

    def debug(self, name, expression, value=r"true"):
        command = ["xcrun", "lldb", "--batch", "-p", str(self.pid), "-o", "thread select 1",
                   "-o", "expression -l c++ -- " + expression, "-o", "process detach"]
        log = self.output / f"{name}.log"
        try:
            result = subprocess.run(command, capture_output=True, text=True, timeout=24)
        except subprocess.TimeoutExpired as error:
            log.write_bytes((error.stdout or b"") + (error.stderr or b""))
            raise ValueError(f"SDL operation {name} timed out; see {log}") from error
        log.write_text(result.stdout + result.stderr)
        observed = re.search(rf"(?m)^\([^\n]*\) \$\d+ = ({value})\s*$", result.stdout)
        if result.returncode or observed is None:
            raise ValueError(f"SDL operation {name} failed; see {log}")
        return observed[1]

    def check_data(self):
        verify_imported_disc(self.support / "Disc")
        if profiles(self.support / "Profile") != self.saved:
            raise ValueError("the controller test changed a saved profile")

    def log_count(self, needle):
        return self.stderr.read_text(errors="replace").count(needle) if self.stderr.is_file() else 0

    def attach(self, name):
        label = "[controls] gamepad connected: Virtual Controller"
        before = self.log_count(label)
        instance = int(self.debug(name, ATTACH, r"[1-9]\d*"))
        self.wait(lambda _: self.log_count(label) == before + 1, name)
        return instance

    def wait(self, predicate, name, seconds=8):
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            rows = self.rows()
            if rows:
                observed = predicate(rows)
                if observed:
                    return observed
            time.sleep(.1)
        raise ValueError(f"no original Temple response for {name}; see {self.output}")

    def rows(self):
        if not self.trace.is_file():
            return []
        with self.trace.open(newline="") as data:
            return [row for row in csv.DictReader(data) if row.get("pressed_scans") is not None
                    and row["level"] == "t1" and row["room"] == "NGCAVE"
                    and row["state"] == "3" and row["replay"] == "0"]

    def neutral(self, after):
        return self.wait(lambda rows: rows[-1] if len(rows) >= 10 and tick(rows[-10]) > after
                         and all(not r["active_scans"] for r in rows[-10:]) else None, "release")

    def control(self, instance, function, control, value, name):
        self.debug(name, f"SDL_SetJoystickVirtual{function}(SDL_GetJoystickFromID({instance}), "
                         f"{control}, {value})")


def tick(row):
    return int(row["tick"])


def position(row):
    return tuple(float(row[name]) for name in ("player_x", "player_y", "player_z"))


def scans(rows, after, wanted):
    return [r for r in rows if tick(r) > tick(after) and wanted in r["active_scans"].split(":")]


def run_controls(run):
    ready = run.wait(lambda rows: rows[-1] if len(rows) >= 20 else None, "original Temple entry", 75)
    first = run.attach("attach")
    start = run.neutral(tick(ready))
    run.control(first, "Axis", 1, -13500, "left-stick-forward")
    move = run.wait(lambda rows: next((r for r in scans(rows, start, "c8")
                                       if math.dist(position(start), position(r)) >= 1), None), "left stick")
    run.control(first, "Axis", 1, 0, "left-stick-center")
    turned_from = run.neutral(tick(move))

    def angle(row):
        change = float(row["yaw"]) - float(turned_from["yaw"])
        return abs(math.atan2(math.sin(change), math.cos(change)))

    run.control(first, "Axis", 2, 25500, "right-stick-right")
    # The right stick steers the original mouse look, so it turns without
    # pressing the arrow keys and stops as soon as the stick goes away.
    turned = run.wait(lambda rows: next((r for r in rows if tick(r) > tick(turned_from)
                                         and angle(r) >= .15), None), "right stick")
    held = run.wait(lambda rows: rows[-1] if angle(rows[-1]) >= angle(turned) + .05 else None,
                    "turning continues while the stick is held")
    disconnected = run.log_count("[controls] gamepad disconnected")
    run.debug("unplug-held-stick", f"SDL_DetachVirtualJoystick({first})")
    released = run.neutral(tick(held))
    if run.log_count("[controls] gamepad disconnected") != disconnected + 1:
        raise ValueError("controller removal did not reach the normal gamepad handler")
    stopped = run.wait(lambda rows: rows[-1] if tick(rows[-1]) >= tick(released) + 20 else None,
                       "turning stops after unplugging")
    if abs(angle(stopped) - angle(released)) > .03:
        raise ValueError("turning continued after unplugging the controller")

    second = run.attach("reattach")
    if second == first:
        raise ValueError("reconnect did not open a new SDL instance")
    floor = run.neutral(tick(released))
    run.control(second, "Button", 0, "true", "south-button-jump")
    jump = run.wait(lambda rows: next((r for r in rows if tick(r) > tick(floor) and
                                       position(r)[1] - position(floor)[1] >= .5), None)
                    if scans(rows, floor, "1d") else None, "south-button jump")
    run.control(second, "Button", 0, "false", "south-button-release")
    centered = run.neutral(tick(jump))

    level = float(centered["pitch"])
    run.control(second, "Axis", 3, 24500, "right-stick-down")
    pitched = run.wait(lambda rows: next((r for r in rows if tick(r) > tick(centered)
                           and float(r["pitch"]) < level - .05), None),
                       "right stick looks down")
    run.control(second, "Axis", 3, 0, "right-stick-pitch-center")
    # The original keyboard glance springs back; the stick keeps the view.
    kept = run.wait(lambda rows: rows[-1] if tick(rows[-1]) >= tick(pitched) + 60 else None,
                    "view after releasing the right stick")
    if float(kept["pitch"]) > level - .04:
        raise ValueError("the view sprang back after releasing the right stick")
    centered = run.neutral(tick(kept))

    # Right Bumper mirrors A and Right Trigger mirrors B, keeping the thumb
    # free to aim. Press and release them independently on the same pad.
    run.control(second, "Button", 10, "true", "right-bumper-jump")
    bumper = run.wait(lambda rows: next(iter(scans(rows, centered, "1d")), None), "bumper jump")
    run.control(second, "Axis", 5, 32767, "right-trigger-kick")
    chord = run.wait(lambda rows: next((r for r in scans(rows, bumper, "39")
                          if "1d" in r["active_scans"].split(":")), None), "bumper and trigger chord")
    run.control(second, "Button", 10, "false", "bumper-release")
    kick_only = run.wait(lambda rows: next((r for r in scans(rows, chord, "39")
                          if "1d" not in r["active_scans"].split(":")), None), "kick remains held")
    run.control(second, "Axis", 5, -32768, "trigger-release")
    run.neutral(tick(kick_only))
    run.debug("detach", f"SDL_DetachVirtualJoystick({second})")
    return {"simulator": run.udid, "pid": run.pid, "room": "NGCAVE", "virtual_instances": [first, second],
            "forward_distance": math.dist(position(start), position(move)), "forward_tick": tick(move),
            "turn_radians": angle(turned), "turn_tick": tick(turned), "held_before_unplug_tick": tick(held),
            "neutral_after_unplug_tick": tick(released),
            "jump_height": position(jump)[1] - position(floor)[1], "jump_tick": tick(jump),
            "pitch_tick": tick(pitched), "pitch_kept": level - float(kept["pitch"]),
            "pitch_kept_tick": tick(kept), "bumper_trigger_chord_tick": tick(chord)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("udid", help="booted test simulator with the installed app and imported disc")
    parser.add_argument("output", type=Path, help="new directory below build/mobile/")
    args = parser.parse_args()
    output = args.output.resolve()
    if ROOT / "build/mobile" not in output.parents:
        parser.error("use a new directory below build/mobile/")
    run = Run(args.udid, output)
    try:
        output.mkdir(parents=True)
        run.start()
        observed = run_controls(run)
        run.check_data()
        result = json.dumps({**run.identity, **observed}, indent=2)
        (output / "report.json").write_text(result + "\n")
        print(result)
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        parser.exit(1, f"iOS gamepad: {exc}\n")
    finally:
        if run.pid is not None:
            sim(args.udid, "terminate", BUNDLE, check=False)


if __name__ == "__main__":
    main()
