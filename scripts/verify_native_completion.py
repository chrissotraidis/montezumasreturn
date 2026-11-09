#!/usr/bin/env python3
"""Exercise the original post-win paths by injecting a private finish action."""

import argparse
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import struct
import subprocess
import sys

from audit_profile import compare, inspect, read_profile, STAGE_SIZE
from inventory_inputs import EXTRACTION, ROOT
from verify_native_profile import PLAYER, TITLE_INPUT


def relink_fixture(output, host):
    # Reuse the exact configured build and replace its telemetry member in a
    # private archive. Do not change the shared object tree or production app.
    commands = json.loads((host / "compile_commands.json").read_text())
    compile_entry = next((row for row in commands
                          if Path(row["file"]) == ROOT / "port/native/telemetry.c"), None)
    if compile_entry is None:
        raise ValueError("could not find the native telemetry object; build the native host first")
    command = shlex.split(compile_entry["command"])
    obj = output / "telemetry.c.o"
    command[command.index("-o") + 1] = str(obj)
    command[command.index("-c") + 1] = str(ROOT / "scripts/fixtures/finish_action.c")
    command.insert(1, "-I" + str(ROOT / "port/native"))
    subprocess.run(command, cwd=compile_entry["directory"], check=True)

    link_target = host.parent / "recomp/recomp_headless"
    line = subprocess.check_output(["ninja", "-t", "commands", "-s", str(link_target)],
                                   cwd=host, text=True).strip()
    tokens = shlex.split(line)
    if tokens[:2] != [":", "&&"] or tokens[-2:] != ["&&", ":"] or "-o" not in tokens:
        raise ValueError("unexpected native headless link command")
    link = tokens[2:-2]
    if link.count("lib/librecomp_gen.a") != 1:
        raise ValueError("expected one native generated archive in the link command")
    archive = output / "librecomp_gen-fixture.a"
    shutil.copyfile(host / "lib/librecomp_gen.a", archive)
    subprocess.run(["xcrun", "ar", "-r", str(archive), str(obj)], check=True)
    binary = output / "recomp_headless_completion_fixture"
    link[link.index("-o") + 1] = str(binary)
    link[link.index("lib/librecomp_gen.a")] = str(archive)
    subprocess.run(link, cwd=host, check=True)
    return binary


def pulse(key, wait):
    return f"key {key} down\nwait 120\nkey {key} up\nwait {wait}\n"


def new_profile(run, initial, stage):
    profile = run / "profile"
    profile.mkdir(parents=True)
    (profile / "player.lst").write_bytes(b"Y*\r\n")
    data = bytearray(initial)
    if stage == 8:
        # Seed only the isolated profile's access fields for the last-stage
        # test. All WPRs and campaign definitions remain original.
        struct.pack_into("<I", data, 0, stage)
        for index in range(1, stage + 1):
            data[4 + index * STAGE_SIZE + 0x48] = 0
    (run / "before.plr").write_bytes(data)
    (profile / PLAYER).write_bytes(data)
    return profile, data


def run_game(output, data, profile, binary, inputs, seconds, stage=None):
    output.mkdir()
    script = output / "input.txt"
    script.write_text(inputs)
    env = dict(os.environ, RECOMP_EXE=str(data / "wmonte.exe"), RECOMP_PROFILE_DIR=str(profile),
               RECOMP_INPUT_SCRIPT=str(script), RECOMP_TRACE_FILES="1", RECOMP_FRAMES=str(output),
               RECOMP_FRAME_EVERY="240", RECOMP_MAX_FRAMES="45000", RECOMP_MAX_SECONDS=str(seconds),
               RECOMP_OBSERVE=str(output / "edges.tsv"))
    for name in ("RECOMP_GUEST_ARGS", "RECOMP_NO_MODS", "RECOMP_PIN_CLOCK",
                 "MONTE_DIAGNOSTIC_FINISH_STAGE"):
        env.pop(name, None)
    if stage is not None:
        env["MONTE_DIAGNOSTIC_FINISH_STAGE"] = str(stage)
    log = output / "run.log"
    with log.open("xb") as file:
        result = subprocess.run([
            sys.executable, str(ROOT / "scripts/run_native.py"), "--binary", str(binary),
        ], cwd=ROOT, env=env, stdout=file, stderr=subprocess.STDOUT, timeout=seconds + 30)
    report = log.read_text(errors="replace")
    expected_close = (result.returncode == 3 and "guest exit code:    2" in report
                      and "stopped:            guest called ExitProcess" in report)
    if ((result.returncode != 0 and not expected_close)
            or "undeliverable calls: none" not in report):
        raise ValueError(f"native diagnostic run failed; see {log}")
    if stage is not None and not re.search(
        rf"^\[completion-fixture\] stage={stage} tick=\d+ unlocked={stage} finish_action=ok$",
        report, re.M,
    ):
        raise ValueError(f"expected the original finish action for stage {stage}; see {log}")
    return report


def verify(output, host, initial, temple_only):
    if inspect(initial)["highest_unlocked_stage_index"] != 0:
        raise ValueError("use the fresh profile produced by verify_native_profile.py")
    output.mkdir(parents=True)
    data = output / "data"
    shutil.copytree(EXTRACTION / "DATA", data)
    shutil.copyfile(data / "lowmem.cfg", data / "Monte.cfg")
    binary = relink_fixture(output, host)
    production = host.parent / "recomp/recomp_headless"

    temple = output / "temple"
    profile, before = new_profile(temple, initial, 0)
    temple_input = TITLE_INPUT + "wait 2200\nguestclick 320 126\nwait 1400\nguestclick 320 258\n"
    run_game(temple / "completion", data, profile, binary, temple_input, 30, stage=0)
    after = read_profile(profile / PLAYER)
    fields = inspect(after)
    if fields["highest_unlocked_stage_index"] != 1 or fields["stages"][0]["best_score"] <= 0:
        raise ValueError("original Temple completion did not save the expected unlock and score")
    (temple / "after.plr").write_bytes(after)
    reload_input = (TITLE_INPUT + "wait 1800\n" + pulse("DOWN", 400) + pulse("LEFT", 400)
                    + pulse("RETURN", 1300) + pulse("RETURN", 0))
    report = run_game(temple / "relaunch", data, profile, production, reload_input, 15)
    if (r'file: open ".\rec.wpr"' not in report.lower()
            or read_profile(profile / PLAYER) != after):
        raise ValueError("stock native host could not reopen the unlock and enter Cat Caves")
    result = {"diagnostic_finish_action": True, "live_campaign_playthrough": False,
              "temple": {"changes": compare(before, after), "relaunch_entered": "rec.wpr"}}

    if not temple_only:
        finale = output / "finale"
        profile, before = new_profile(finale, initial, 8)
        shutil.copyfile(EXTRACTION / "DATA/Monte.cfg", data / "Monte.cfg")
        finale_input = (TITLE_INPUT.replace("wait 4200", "wait 14500") + "wait 2600\n"
                        + pulse("DOWN", 400) * 3 + pulse("RETURN", 1300) + pulse("RETURN", 0))
        report = run_game(finale / "completion", data, profile, binary, finale_input, 155, stage=8)
        after = read_profile(profile / PLAYER)
        if (r'file: open ".\wood.wpr"' not in report.lower()
                or not re.search(r'smacker: open .*FINAL\.SMK.*1530 frames', report)
                or inspect(after)["highest_unlocked_stage_index"] != 9):
            raise ValueError("expected original WOOD finish, final movie and post-movie save")
        (finale / "after.plr").write_bytes(after)
        result["finale"] = {"changes": compare(before, after), "movie": "FINAL.SMK"}

    (output / "report.json").write_text(json.dumps(result, indent=2) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="new directory below the ignored build/ tree")
    parser.add_argument("profile", type=Path, help="fresh .plr from verify_native_profile.py")
    parser.add_argument("--temple-only", action="store_true", help="skip the full length final movie")
    args = parser.parse_args()
    output = args.output.resolve()
    if ROOT / "build" not in output.parents:
        parser.error("output must be below the ignored build/ tree")
    try:
        verify(output, ROOT / "build/native/host", read_profile(args.profile), args.temple_only)
    except (OSError, ValueError, subprocess.CalledProcessError, subprocess.TimeoutExpired) as exc:
        parser.exit(1, f"native completion diagnostic: {exc}\n")
    print(f"Original finish paths passed; private diagnostic report: {output / 'report.json'}")


if __name__ == "__main__":
    main()
