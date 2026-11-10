#!/usr/bin/env python3
"""Relink the simulator's offscreen target with private campaign input."""

import argparse
import json
from pathlib import Path
import shlex
import shutil
import subprocess


ROOT = Path(__file__).resolve().parents[1]


def relink(host):
    commands = json.loads((host / "compile_commands.json").read_text())
    work = host.parent / "campaign-link"
    work.mkdir(exist_ok=True)

    def compile_source(reference, source, name, *flags, target="recomp_headless"):
        row = next(row for row in commands if Path(row["file"]).name == reference and
                   f"{target}.dir" in row["command"])
        command = shlex.split(row["command"])
        obj = work / name
        command[command.index("-o") + 1] = str(obj)
        command[command.index("-c") + 1] = str(source)
        command[1:1] = flags
        subprocess.run(command, cwd=row["directory"], check=True)
        return str(obj)

    kit = ROOT / "local/tools/recomp-toolkit"
    native = ROOT / "port/native"
    ios = ROOT / "port/ios"
    telemetry = compile_source("telemetry.c", native / "telemetry.c", "telemetry.c.o",
                               "-Dmontezuma_trace_gameplay_tick=montezuma_fixture_original_tick",
                               target="recomp_gen")
    archive = work / "librecomp_gen-campaign.a"
    shutil.copyfile(host / "lib/librecomp_gen.a", archive)
    subprocess.run(["xcrun", "ar", "-r", str(archive), telemetry], check=True)

    replacements = {
        "headless_main.cpp.o": compile_source("headless_main.cpp", kit / "host/headless_main.cpp",
            "headless_main.cpp.o", "-Dmain=montezuma_fixture_original_main", "-DMONTE_CAMPAIGN_AUDIO_CLOCK=1"),
        "input_script_host.cpp.o": compile_source("input_script_host.cpp", kit / "host/input_script_host.cpp",
            "input_script_host.cpp.o", "-Dhost_input_script_tick=montezuma_fixture_original_script_tick"),
    }
    extras = [
        compile_source("input_script_host.cpp", ROOT / "scripts/fixtures/ios_campaign_input.cpp",
                       "ios_campaign_input.cpp.o", "-I" + str(native), "-I" + str(ios)),
        # Use the app's disc recipe so the private verifier checks the same
        # generated ISO manifest and uses the same compile definitions.
        compile_source("disc.cpp", ios / "disc.cpp", "disc.cpp.o", target="recomp_app"),
    ]
    target = host.parent / "ios/recomp/recomp_headless.app/recomp_headless"
    line = subprocess.check_output(["ninja", "-t", "commands", "-s", str(target)], cwd=host, text=True)
    tokens = shlex.split(line)
    if (tokens[:2] != [":", "&&"] or tokens[-2:] != ["&&", ":"] or
            tokens.count("lib/librecomp_gen.a") != 1 or "-o" not in tokens):
        raise ValueError("unexpected iOS offscreen link recipe")
    command = tokens[2:-2]
    for name, obj in replacements.items():
        matches = [i for i, token in enumerate(command) if Path(token).name == name]
        if len(matches) != 1:
            raise ValueError(f"expected one {name} in the link recipe")
        command[matches[0]] = obj
    binary = target.parents[1] / "recomp_ios_campaign"
    command[command.index("-o") + 1] = str(binary)
    command[command.index("lib/librecomp_gen.a")] = str(archive)
    subprocess.run(command + extras, cwd=host, check=True)
    return binary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("host", type=Path)
    args = parser.parse_args()
    print(relink(args.host.resolve()))


if __name__ == "__main__":
    main()
