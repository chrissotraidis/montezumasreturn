"""Compare the Cat Caves transfer inputs on the host and assembled cartridge."""
import argparse
import csv
import io
import json
import os
from pathlib import Path
import re
import subprocess


def entry_rows(sim, level, recording, stage):
    # Start stays held for two samples. The stick first turns on tick two.
    # Pause stops the physics clock on ticks 60 through 69.
    controls = []
    for tick in range(86):
        if 60 <= tick < 70:
            continue
        held = 8 if 2 <= tick < 24 else 1 if 25 <= tick < 55 else 0
        controls.append(f"{held} .016")
    result = subprocess.run(
        [str(sim.resolve()), str(level), str(recording), "feedback"],
        input="\n".join([*controls, "STOP", ""]), capture_output=True, text=True,
        check=True, env={**os.environ, "MR64_START_FIRST": "1", "MR64_LEVEL_NAME": stage},
    )
    return list(csv.DictReader(io.StringIO("\n".join(
        line for line in result.stdout.splitlines() if not line.startswith("ENT,")
    ))))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sim", type=Path)
    parser.add_argument("level", type=Path)
    parser.add_argument("recording", type=Path)
    parser.add_argument("cartridge_log", type=Path)
    args = parser.parse_args()
    rows = entry_rows(args.sim, args.level, args.recording, "rec")
    log = args.cartridge_log.read_text().split("MR64 campaign entered rom:/rec/ room=SEEYA", 1)
    if len(log) != 2 or len(rows) != 77:
        raise SystemExit("Missing Cat entry or host simulation steps")
    samples = re.findall(r"MR64 live input=([0-9a-f]+) pos=([^,]+),([^,]+),([^ ]+) yaw=([^ ]+) stage=([.\d]+)", log[1])
    timeline = {r["stage_seconds"]: r for r in rows}
    if [s[0] for s in samples] != ["0008", "0000", "0001", "0000"]:
        raise SystemExit("Cat turn, walk or release missing")
    for _, x, y, z, yaw, stage in samples:
        row = timeline.get(stage)
        if row is None or [x, y, z, yaw] != [row[f] for f in ("player_x", "player_y", "player_z", "yaw")]:
            raise SystemExit(f"Cat position or heading differs at {stage}")
    final = re.search(r"MR64 Cat input accepted room=(\w+) hats=(\d+) yaw=([-.\d]+) stage=([.\d]+)", log[1])
    fields = ("room", "lives", "yaw", "stage_seconds")
    if not final or final.groups() != tuple(rows[-1][f] for f in fields):
        raise SystemExit("Cat resumed state differs from host")
    print(json.dumps(dict(inputs=len(rows)-1, matched_controls=len(samples),
                          resumed={f: rows[-1][f] for f in fields}), indent=2))


if __name__ == "__main__":
    main()
