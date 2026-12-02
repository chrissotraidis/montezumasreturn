"""Compare the neutral entrance camera against the first 160 original Mac updates."""
import argparse
import csv
from itertools import islice
import json
import math
import os
from pathlib import Path
import subprocess


def compare(sim, assets, recording, native):
    with native.open(newline="") as stream:
        reference = list(islice(csv.DictReader(stream), 160))
    if len(reference) != 160:
        raise ValueError("Expected 160 native entrance updates")
    stage = reference[0]["level"]
    for i, row in enumerate(reference, 1):
        if (int(row["tick"]) != i or row["level"] != stage or row["replay"] != "0"
                or row["state"] != "3" or row["active_scans"] or row["pressed_scans"]):
            raise ValueError(f"Expected uninterrupted neutral gameplay at update {i}")
    inputs = "".join(f"0 {row['sim_dt']}\n" for row in reference)
    result = subprocess.run(
        [sim.resolve(), assets / "level.bin", recording, "feedback"],
        input=inputs + "STOP\n", text=True, capture_output=True, check=True,
        env={**os.environ, "MR64_START_FIRST": "1", "MR64_LEVEL_NAME": stage},
    )
    host = list(csv.DictReader(line for line in result.stdout.splitlines()
                               if line.startswith("tick,") or line[:1].isdigit()))
    if len(host) != len(reference) + 1 or host[0]["room"] != reference[0]["room"]:
        raise ValueError("Host replay did not start at the native entrance")
    host = host[1:]  # Simulator emits the spawn state before it consumes any input.
    def first_rise(rows):
        return next((i for i, row in enumerate(rows, 1) if float(row["pitch"]) > -1.56), None)
    errors = [abs(float(a["pitch"]) - float(b["pitch"])) for a, b in zip(host, reference)]
    if not all(math.isfinite(error) for error in errors):
        raise ValueError("Invalid camera angle")
    return dict(stage=stage, updates=len(host), native_first_rise=first_rise(reference),
                host_first_rise=first_rise(host), max_pitch_error=max(errors),
                mean_pitch_error=sum(errors) / len(errors))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("sim", "assets", "recording", "native"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    report = compare(**vars(args))
    print(json.dumps(report, indent=2))
    if report["native_first_rise"] != report["host_first_rise"] or report["max_pitch_error"] > .01:
        raise SystemExit("Entrance pitch differs from the native recording")
