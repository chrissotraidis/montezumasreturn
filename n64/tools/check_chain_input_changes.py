"""Check held-button changes and player movement between ordinary campaign checkpoints."""
import argparse
import csv
import json
from pathlib import Path
import struct

from campaign_room_pacing import STAGES


def expected_changes(folder, stage):
    data = (folder / "fs" / stage / "live-route.bin").read_bytes()
    count = int.from_bytes(data[8:12], "big")
    if data[:8] != b"MR64RP01" or count < 2 or len(data) != 12 + 6 * count:
        raise ValueError(f"{stage}: invalid recorded route")
    with (folder / f"{stage}.csv").open(newline="") as source:
        rows = csv.DictReader(source)
        initial = next(rows)
        if initial["tick"] != "1" or initial["level"] != stage:
            raise ValueError(f"{stage}: missing initial host state")
        changes = []
        previous = None
        for tick, ((_, held), row) in enumerate(zip(struct.iter_unpack(">fH", data[12:]), rows, strict=True), 1):
            if int(row["tick"]) != tick + 1 or row["level"] != stage:
                raise ValueError(f"{stage}: unexpected host tick {tick}")
            if tick == 1:
                first_clock = row["stage_seconds"]
            # The entry can retain the menu's last held state. The exit marker
            # precedes the final input diagnostic. Both endpoints have chain checkpoints.
            if 1 < tick < count and held != previous:
                position = ",".join(row[key] for key in ("player_x", "player_y", "player_z"))
                changes.append(f"MR64 live input={held:04x} pos={position} yaw={row['yaw']} stage={row['stage_seconds']}")
            previous = held
    return count, first_clock, changes


def check(folder, log, through):
    result = {}
    with log.open() as source:
        lines = (line.removeprefix("mupen64plus: IS64: ").rstrip() for line in source)
        for index, stage in enumerate(STAGES):
            count, first_clock, expected = expected_changes(folder, stage)
            marker = f"MR64 chain audio stage={index} input="
            if not next((line for line in lines if line.startswith(marker + "1 frames=")), None):
                raise ValueError(f"{stage}: missing entrance")
            matched = 0
            for line in lines:
                if line.startswith(marker + f"{count} frames="):
                    break
                if line.startswith("MR64 chain audio stage="):
                    raise ValueError(f"{stage}: unexpected stage boundary")
                if not line.startswith("MR64 live input=") or line.endswith(" stage=" + first_clock):
                    continue
                if matched >= len(expected) or expected[matched] != line:
                    raise ValueError(f"{stage}: unexpected input change {matched + 1}: {line}")
                matched += 1
            else:
                raise ValueError(f"{stage}: missing exit")
            if matched != len(expected):
                raise ValueError(f"{stage}: missing {len(expected) - matched} input changes")
            result[stage] = matched
            if stage == through:
                break
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="host CSV files and staged fs directory")
    parser.add_argument("log", type=Path)
    parser.add_argument("--through", choices=STAGES, default=STAGES[-1])
    args = parser.parse_args()
    print(json.dumps(check(args.folder, args.log, args.through), indent=2))
