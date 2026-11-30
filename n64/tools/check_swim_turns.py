"""Replay a native Dragonfly dive and compare both underwater angular velocities."""
import argparse
import csv
import json
import math
import os
from pathlib import Path
import subprocess

from sim_feedback import KEYS


def compare(native, sim, assets, recording, rom_log=None):
    with (native / "keys.csv").open(newline="") as stream:
        changes = {int(r["sequence"]): r["held_for_next_tick"] for r in csv.DictReader(stream)}
    if list(changes.values()) != ["", "up", "", "down:right", "down", "ctrl", "", "left:up", "space", "", "stop"]:
        raise ValueError("expected the opening dive, both turns and both strokes")
    first = next(i for i, keys in changes.items() if keys == "down:right")
    stop = max(changes)
    with (native / "entities.csv").open(newline="") as stream:
        player = {int(r["tick"]): r for r in csv.DictReader(stream) if r["id"] == "PLAYER"}
    with (native / "campaign.csv").open(newline="") as stream:
        rows = [r for r in csv.DictReader(stream) if int(r["tick"]) < stop]
    if [int(r["tick"]) for r in rows] != list(range(1, stop)) or rows[0]["room"] != "WENTER":
        raise ValueError("incomplete native entrance trace")
    controls = []
    held = ""
    for i, r in enumerate(rows, 1):
        held = changes.get(i, held)
        mask = sum(1 << j for j, name in enumerate(KEYS) if name in held.split(":"))
        controls.append(f"{mask:x} {r['sim_dt']}\n")
        if i >= first and (r["room"], r["locomotion"], r["score"], r["treasure"]) != ("HICHAIR", "2", "4000", "8"):
            raise ValueError(f"native swimmer left the expected sequence at {i}")
    run = subprocess.run([sim.resolve(), assets / "level.bin", recording, "feedback"],
                         input="".join(controls) + "STOP\n", text=True, capture_output=True, check=True,
                         env={**os.environ, "MR64_START_FIRST": "1", "MR64_LEVEL_NAME": "water",
                              "MR64_SWIM_ORIENTATION_TRACE": "1"})
    samples = [line.split() for line in run.stderr.splitlines() if line.startswith("MR64A ")]
    if [int(s[1]) for s in samples] != list(range(1, stop + 1)):
        raise ValueError("incomplete host orientation trace")
    if rom_log is not None:
        lines = rom_log.read_text().splitlines()
        if not any(line.startswith("MR64 DONE ok swimming component ") for line in lines):
            raise ValueError("cartridge did not complete the swimming route")
        cartridge = [line.split() for line in lines if line.startswith("MR64A ")]
        if len(cartridge) != len(samples):
            raise ValueError("cartridge orientation trace length differs")
        for expected, actual in zip(samples, cartridge):
            if (len(actual) != 7 or actual[:2] != expected[:2] or actual[6] != expected[6]
                    or not all(abs(float(a) - float(b)) <= 1e-6
                               for a, b in zip(actual[2:6], expected[2:6]))):
                raise ValueError(f"cartridge orientation differs at host tick {expected[1]}")
        samples = cartridge
    errors = []
    for i in range(first, stop):
        sample = samples[i]  # simulator tick one is the spawn before the first input
        if sample[6] != "2":
            raise ValueError(f"host swimmer left the water at {i}")
        pair = [abs(float(player[i][name]) - float(sample[col])) for name, col in
                (("orientation_yaw_rate", 4), ("orientation_pitch_rate", 5))]
        if not all(math.isfinite(e) for e in pair):
            raise ValueError(f"invalid rate at {i}")
        errors.append(pair)
    return dict(updates=len(errors), max_yaw_rate_error=max(e[0] for e in errors),
                max_pitch_rate_error=max(e[1] for e in errors))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("native", "sim", "assets", "recording"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--rom-log", type=Path, help="also verify the cartridge orientation trace")
    report = compare(**vars(parser.parse_args()))
    print(json.dumps(report, indent=2))
    if max(report["max_yaw_rate_error"], report["max_pitch_rate_error"]) > 1e-6:
        raise SystemExit("Underwater turn rates differ from the native route")
