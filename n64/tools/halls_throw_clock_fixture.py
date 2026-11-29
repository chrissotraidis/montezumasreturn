"""Compare a boss countdown from its first visible value to animation acceptance."""
import argparse
import csv
import struct
from pathlib import Path


def prepare(directory, output):
    with (directory / "campaign.csv").open(newline="") as stream:
        delta = {int(r["tick"]): float(r["sim_dt"]) for r in csv.DictReader(stream) if r["sim_dt"]}
    records = bytearray()
    previous = 0
    following = False
    captured = accepted = 0
    with (directory / "entities.csv").open(newline="") as stream:
        for row in csv.DictReader(stream):
            if row["id"] != "MBOSS" or row["active"] != "1" or not row["throw_timer"]:
                continue
            current = float(row["throw_timer"])
            start = current > previous
            previous = current
            if start:
                if following or float(row["throw_min"]) != 0 or float(row["throw_max"]) != 1:
                    raise ValueError("Unexpected cooldown restart or bounds")
                following = True
                captured += 1
            if following:
                take = row["throw_phase"] == "5"
                records.extend(struct.pack(">ffBBBB", delta[int(row["tick"])], current,
                                           start, take, int(row["throw_ready"]), 0))
                if take:
                    accepted += 1
                    following = False
    if not captured or captured != accepted:
        raise ValueError("Incomplete throw countdown")
    output.write_bytes(b"MR64TC01" + records)
    print(f"{directory.name}: {captured} observed cooldowns, {len(records)//12} compared updates")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    prepare(args.directory, args.output)
