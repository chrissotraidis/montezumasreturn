#!/usr/bin/env python3
"""Drive the native headless game with original key input and per-tick feedback.

Use --route with a private Python module defining control(frame). Return an
iterable of held key names, or None to finish and release all keys. The frame
contains the last completed original tick, the campaign row (or None before
the first update), and entity rows grouped by ID. CSV values remain strings.
The default route creates a fresh profile and jumps onto Temple's east
ledge. The shipped app is unchanged.
"""

import argparse
import csv
from dataclasses import dataclass
import importlib.util
import json
import math
import os
from pathlib import Path
import shlex
import shutil
import signal
import socket
import struct
import subprocess
import sys
import tempfile
import time
from typing import Optional

from inventory_inputs import EXTRACTION, ROOT
from audit_profile import read_profile
from verify_native_profile import NEW_PLAYER_INPUT, PLAYER


KEYS = ("up", "down", "left", "right", "ctrl", "shift", "space", "z", "x", "pageup", "pagedown")
PACKET = struct.Struct("!II")
STOP = 0x80000000
TEMPLE_MENU = NEW_PLAYER_INPUT + "wait 2200\nguestclick 320 126\nwait 1400\nguestclick 320 258\n"


@dataclass(frozen=True)
class Frame:
    sequence: int
    tick: int
    campaign: Optional[dict]
    entities: dict


class Trace:
    def __init__(self, path):
        self.path = path
        self.file = self.rows = None

    def read(self):
        if self.file is None:
            if not self.path.is_file():
                return []
            self.file = self.path.open(newline="")
            self.rows = csv.DictReader(self.file)
        return list(self.rows)

    def close(self):
        if self.file is not None:
            self.file.close()


def relink(output, host):
    # Read the configured host's recipes. Replace only the telemetry member in
    # a private copy of the archive, and leave the standard GUI binary alone.
    commands = json.loads((host / "compile_commands.json").read_text())

    def compile_source(reference, source, name, extra=()):
        row = next((d for d in commands if Path(d["file"]).name == reference and
                    (reference != "input_script_host.cpp" or "recomp_headless.dir" in d["command"])), None)
        if row is None:
            raise ValueError(f"native compile recipe unavailable: {reference}")
        command = shlex.split(row["command"])
        obj = output / name
        command[command.index("-o") + 1] = str(obj)
        command[command.index("-c") + 1] = str(source)
        command[1:1] = extra
        subprocess.run(command, cwd=row["directory"], check=True)
        return str(obj)

    native = ROOT / "port/native"
    objects = [
        compile_source("telemetry.c", native / "telemetry.c", "telemetry.c.o",
                       ("-Dmontezuma_trace_gameplay_tick=montezuma_fixture_original_tick",)),
        compile_source("telemetry.c", native / "entity_trace.c", "entity_trace.c.o"),
        compile_source("input_script_host.cpp", ROOT / "scripts/fixtures/feedback_input.cpp",
                       "feedback_input.cpp.o", ("-I" + str(native),)),
    ]
    archive = output / "librecomp_gen-feedback.a"
    shutil.copyfile(host / "lib/librecomp_gen.a", archive)
    subprocess.run(["xcrun", "ar", "-r", str(archive), *objects], check=True)
    target = host.parent / "recomp/recomp_headless"
    line = subprocess.check_output(["ninja", "-t", "commands", "-s", str(target)], cwd=host, text=True)
    tokens = shlex.split(line)
    if (tokens[:2] != [":", "&&"] or tokens[-2:] != ["&&", ":"] or
            tokens.count("lib/librecomp_gen.a") != 1 or "-o" not in tokens):
        raise ValueError("unexpected native headless link recipe")
    command = tokens[2:-2]
    binary = output / "recomp_headless_feedback_fixture"
    command[command.index("-o") + 1] = str(binary)
    command[command.index("lib/librecomp_gen.a")] = str(archive)
    subprocess.run(command, cwd=host, check=True)
    return binary


def recv_packet(connection, process, deadline):
    packet = bytearray()
    while len(packet) < PACKET.size and process.poll() is None and time.monotonic() < deadline:
        try:
            block = connection.recv(PACKET.size - len(packet))
        except socket.timeout:
            continue
        if not block:
            return None
        packet.extend(block)
    return PACKET.unpack(packet) if len(packet) == PACKET.size else None


def control_game(listener, process, output, controller, deadline):
    campaign, objects = (Trace(output / name) for name in ("campaign.csv", "entities.csv"))
    previous = 0
    try:
        while process.poll() is None and time.monotonic() < deadline:
            try:
                connection, _ = listener.accept()
                break
            except socket.timeout:
                continue
        else:
            return None
        with connection, (output / "keys.csv").open("w", newline="") as log:
            connection.settimeout(0.25)
            writer = csv.writer(log)
            writer.writerow(("sequence", "prior_tick", "held_for_next_tick"))
            last_mask = None
            while (packet := recv_packet(connection, process, deadline)) is not None:
                sequence, tick = packet
                if sequence != previous + 1:
                    raise ValueError("unexpected private controller sequence")
                previous = sequence
                rows = campaign.read()
                row = rows[-1] if rows and int(rows[-1]["tick"]) == tick else None
                entities = {}
                for entity in objects.read():
                    if row and int(entity["tick"]) == tick and entity["level"] == row["level"]:
                        entities.setdefault(entity["id"], []).append(entity)
                frame = Frame(sequence, tick, row, entities)
                desired = controller(frame)
                names = set() if desired is None else set(desired)
                if names - set(KEYS):
                    raise ValueError(f"unknown held keys: {sorted(names - set(KEYS))}")
                mask = STOP if desired is None else sum(1 << i for i, key in enumerate(KEYS) if key in names)
                connection.sendall(PACKET.pack(sequence, mask))
                if mask != last_mask:
                    writer.writerow((sequence, tick, "stop" if mask == STOP else ":".join(sorted(names))))
                    log.flush()
                    last_mask = mask
                if mask == STOP:
                    return frame
        return None
    finally:
        campaign.close()
        objects.close()


def authored_exit_frame(output, expected_level, *, perfect_bonus=False, bonus_timeout=False, campaign_index=None):
    """Observe an authored exit after gameplay stops requesting key input."""
    path = output / "campaign.csv"
    if not path.exists():
        return None
    last = None
    with path.open(newline="") as stream:
        for last in csv.DictReader(stream):
            pass
    bonus = perfect_bonus or bonus_timeout
    if not last or any(last.get(key) != value for key, value in
                       (("level", expected_level.lower()), ("state", "6" if bonus else "4"),
                        ("exit_flag", "0" if bonus else "1"),
                        ("replay", "0"), ("campaign_enabled", "0" if campaign_index is None else "1"))):
        return None
    if campaign_index is not None and (last.get("campaign_index") != str(campaign_index) or
            last.get("level_mode") not in (("2",) if bonus else ("0", "1"))):
        return None
    try:
        tick, lives, health = int(last["tick"]), int(last["lives"]), float(last["health"])
        if bonus:
            total = int(last["treasure_total"])
            timer = float(last["timer"])
            found = int(last["treasure"])
            if total <= 0 or not 0 <= found <= total or not math.isfinite(timer):
                return None
            if perfect_bonus and (found != total or timer <= 0):
                return None
            if bonus_timeout and (found == total or timer != 0):
                return None
    except (KeyError, TypeError, ValueError):
        return None
    if tick <= 0 or lives <= 0 or not math.isfinite(health) or health <= 0:
        return None
    # Sequence zero explicitly denotes a terminal trace observation, not a
    # controller packet. Preserve all actual key packets in keys.csv.
    return Frame(0, tick, last, {})


def run_feedback(output, controller, *, host=ROOT / "build/native/host", seconds=32,
                 menu=TEMPLE_MENU, entity_ids="PLAYER,EAGLEX*,WATGEO,GOG", clock_step=0,
                 guest_args=None, resume_profile=None, close_on_stop=False, fmv=False, frame_every=300,
                 terminal_level=None, perfect_bonus=False, bonus_timeout=False, campaign_index=None,
                 prepare_private_data=None):
    output = output.resolve()
    if ROOT / "build" not in output.parents or seconds < 1 or frame_every < 1:
        raise ValueError("use a new directory below build/ and a positive wall-clock cap")
    if resume_profile is not None:
        if guest_args is not None:
            raise ValueError("reopen a campaign profile from the menus without direct level arguments")
        player_list = (resume_profile / "player.lst").read_bytes()
        if player_list != b"Y*\r\n":
            raise ValueError("resume expects the Y player created by the feedback fixture")
        initial_save = read_profile(resume_profile / PLAYER)
    output.mkdir(parents=True)
    if resume_profile is not None:
        profile = output / "profile"
        profile.mkdir()
        (profile / "player.lst").write_bytes(player_list)
        (profile / PLAYER).write_bytes(initial_save)
        (output / "before.plr").write_bytes(initial_save)
    data = output / "data"
    subprocess.run(["cp", "-cR", str(EXTRACTION / "DATA"), str(data)], check=True)
    if prepare_private_data is not None:
        prepare_private_data(data)
    if not fmv:
        shutil.copyfile(data / "lowmem.cfg", data / "Monte.cfg")
    (output / "menu.keys").write_text(menu)
    binary = relink(output, host.resolve())
    with tempfile.TemporaryDirectory(prefix="monte-feedback-", dir="/tmp") as private, \
            socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as listener:
        path = str(Path(private) / "keys")
        listener.bind(path)
        listener.listen(1)
        listener.settimeout(0.25)
        env = dict(os.environ)
        for name in ("RECOMP_GUEST_ARGS", "RECOMP_PIN_CLOCK", "RECOMP_NO_MODS",
                     "MONTE_GAMEPLAY_TRACE", "MONTE_FEEDBACK_CLOSE_ON_STOP"):
            env.pop(name, None)
        env.update(MONTE_FEEDBACK_SOCKET=path, MONTE_CAMPAIGN_TRACE=str(output / "campaign.csv"),
                   MONTE_ENTITY_TRACE=str(output / "entities.csv"), MONTE_ENTITY_IDS=entity_ids,
                   RECOMP_EXE=str(data / "wmonte.exe"), RECOMP_PROFILE_DIR=str(output / "profile"),
                   RECOMP_INPUT_SCRIPT=str(output / "menu.keys"), RECOMP_FRAMES=str(output),
                   RECOMP_FRAME_EVERY=str(frame_every), RECOMP_MAX_SECONDS=str(seconds), RECOMP_MAX_FRAMES="0",
                   RECOMP_TRACE_IMPORTS=("ExitProcess,SmackDoFrame,SmackClose" if fmv else "ExitProcess"))
        if close_on_stop:
            env["MONTE_FEEDBACK_CLOSE_ON_STOP"] = "1"
        if clock_step:
            env["RECOMP_PIN_CLOCK"] = f"100:{clock_step}"
        if guest_args is not None:
            env["RECOMP_GUEST_ARGS"] = guest_args
        with (output / "run.log").open("xb") as log:
            process = subprocess.Popen([sys.executable, str(ROOT / "scripts/run_native.py"),
                                        "--binary", str(binary)], cwd=ROOT, env=env, stdout=log,
                                       stderr=subprocess.STDOUT, start_new_session=True)
            deadline = time.monotonic() + seconds + 15
            try:
                final = control_game(listener, process, output, controller, deadline)
            finally:
                try:
                    process.wait(timeout=max(1, deadline - time.monotonic()))
                except subprocess.TimeoutExpired:
                    os.killpg(process.pid, signal.SIGTERM)
                    process.wait(timeout=5)
    log = (output / "run.log").read_text(errors="replace")
    guest_close = process.returncode == 3 and "guest exit code:    2" in log
    if (process.returncode != 0 and not guest_close) or "undeliverable calls: none" not in log:
        raise ValueError(f"native host did not shut down cleanly; see {output / 'run.log'}")
    if terminal_level:
        observed = authored_exit_frame(output, terminal_level, perfect_bonus=perfect_bonus, bonus_timeout=bonus_timeout, campaign_index=campaign_index)
        if observed is None:
            raise ValueError(f"expected authored {terminal_level} exit was not observed; see {output}")
        (output / "terminal-exit.json").write_text(json.dumps(dict(
            method="authored exit observed after gameplay feedback", expected_level=terminal_level.lower(),
            tick=observed.tick, perfect_bonus=perfect_bonus, bonus_timeout=bonus_timeout, campaign_index=campaign_index, controller_returned_stop=final is not None, clean_native_close=True), indent=2) + "\n")
        final = observed
    if final is None:
        raise ValueError(f"controller did not finish before native close; see {output}")
    (output / "report.json").write_text(json.dumps(final.campaign, indent=2) + "\n")
    return final


class OpeningLedge:
    """Let the opening fall finish, then jump onto NGCAVE's east ledge."""

    def __init__(self):
        self.phase = "fall"
        self.until = 0
        self.descended = False

    def __call__(self, frame):
        row = frame.campaign
        if not row or row["room"] != "NGCAVE":
            return ()
        if row["campaign_enabled"] != "1" or row["replay"] != "0":
            raise ValueError("expected live campaign gameplay through the original menus")
        players = frame.entities.get("PLAYER")
        if not players:
            return ()
        x, y, z, elapsed = (float(row[k]) for k in ("player_x", "player_y", "player_z", "stage_seconds"))
        vx, vy, vz = (float(players[0][k]) for k in ("vx", "vy", "vz"))
        # A stationary landing near the lip can finish just behind the usual path.
        at_landing = z <= 177.1 or (z <= 177.25 and max(abs(vx), abs(vy), abs(vz)) < .01)
        if self.phase == "fall" and 13.6 <= y <= 13.8 and at_landing and abs(vz) < 0.08:
            self.phase = "align"
        if self.phase == "align":
            # Floor friction continues to move the player after release.
            if z + 0.18 * vz > 176.22:
                return ("up",)
            self.phase = "settle"
        if self.phase == "settle" and abs(vz) < 0.08:
            self.phase, self.until = "jump", elapsed + 2
            return ("ctrl", "x")
        if self.phase == "jump":
            self.descended |= vy < -0.12
            if (self.descended and -14.6 < x < -12.8 and 14.18 < y < 14.65 and
                    abs(vy) < 0.08 and abs(vx) < 0.35):
                return None
            if elapsed >= self.until:
                raise ValueError(f"opening jump did not land on east ledge: {(x, y, z)}")
            # Brake with the opposite strafe key in the air instead of
            # assuming that releasing a key immediately stops the player.
            target_vx = max(-2.7, min(2.7, (-13.95 - x) * 5))
            if vx < target_vx - 0.22:
                return ("x",)
            if vx > target_vx + 0.22:
                return ("z",)
        return ()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--route", type=Path, help="Python module providing control(frame)")
    parser.add_argument("--menu", type=Path, help="original front-end input script; default creates Y and starts Temple")
    parser.add_argument("--resume-profile", type=Path,
                        help="copy a prior fixture's Y profile unchanged and reopen it from the menus")
    parser.add_argument("--entity-ids", default="PLAYER,EAGLEX*,WATGEO,GOG")
    parser.add_argument("--seconds", type=int, default=32)
    parser.add_argument("--frame-every", type=int, default=300, help="capture every N original presentations")
    parser.add_argument("--clock-step", type=int, default=0, metavar="MS",
                        help="pin the test clock to this many milliseconds per present (default: wall time)")
    parser.add_argument("--guest-args", help="explicit original command line for a separate diagnostic")
    parser.add_argument("--close-on-stop", action="store_true",
                        help="close through the original message loop as soon as the route stops")
    terminal = parser.add_mutually_exclusive_group()
    terminal.add_argument("--accept-level-exit", metavar="LEVEL",
                        help="require and report the authored direct-level exit after gameplay feedback ends")
    terminal.add_argument("--accept-perfect-bonus", choices=[f"bonus{i}" for i in range(1, 10)],
                          help="require a live direct bonus finish with all treasure and time remaining")
    terminal.add_argument("--accept-bonus-timeout", choices=[f"bonus{i}" for i in range(1, 10)],
                          help="require a timed-out round with treasure remaining")
    parser.add_argument("--campaign-index", type=int, choices=range(9),
                        help="verify the terminal exit in this campaign stage instead of a direct level")
    parser.add_argument("--fmv", action="store_true",
                        help="retain the retail configuration for movie playback")
    args = parser.parse_args()
    if not 0 <= args.clock_step <= 100:
        parser.error("--clock-step must be in 0..100 ms")
    if args.campaign_index is not None and not (args.accept_level_exit or args.accept_perfect_bonus or args.accept_bonus_timeout):
        parser.error("--campaign-index requires a terminal exit check")
    if args.resume_profile and not args.menu:
        parser.error("--resume-profile requires a --menu input script")
    try:
        controller = OpeningLedge()
        verify = None
        if args.route:
            spec = importlib.util.spec_from_file_location("native_route", args.route)
            if spec is None or spec.loader is None:
                raise ValueError("--route must name a Python module")
            module = importlib.util.module_from_spec(spec)
            sys.modules[spec.name] = module
            spec.loader.exec_module(module)
            controller = getattr(module, "control", None)
            if not callable(controller):
                raise ValueError("route module must define control(frame)")
            verify = getattr(module, "verify", None)
            if verify is not None and not callable(verify):
                raise ValueError("route verify(output) must be callable")
        frame = run_feedback(args.output, controller, seconds=args.seconds, entity_ids=args.entity_ids,
                             clock_step=args.clock_step,
                             guest_args=args.guest_args,
                             resume_profile=args.resume_profile,
                             close_on_stop=args.close_on_stop,
                             terminal_level=args.accept_level_exit or args.accept_perfect_bonus or args.accept_bonus_timeout,
                             perfect_bonus=bool(args.accept_perfect_bonus), bonus_timeout=bool(args.accept_bonus_timeout), campaign_index=args.campaign_index,
                             fmv=args.fmv, frame_every=args.frame_every,
                             menu=(args.menu.read_text() if args.menu else
                                   "" if args.guest_args is not None else TEMPLE_MENU))
        if verify:
            verify(args.output.resolve())
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        parser.exit(1, f"native feedback diagnostic: {exc}\n")
    outcome = "Observed authored level exit" if args.accept_level_exit else "Controller finished"
    print(f"{outcome} at original tick {frame.tick}; evidence: {args.output}")


if __name__ == "__main__":
    main()
