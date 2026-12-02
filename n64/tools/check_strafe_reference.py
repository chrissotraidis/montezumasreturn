"""Compare displayed cartridge stride phases with the 16 ms Temple sidestep fixture."""
import argparse
import csv
import json
from pathlib import Path

from check_player_view import read_probe


def compare(native, cartridge):
    with native.open() as stream:
        poses = {int(row["tick"]): row for row in csv.DictReader(stream)
                 if row["id"] == "PLAYER_LEGS" and row["node"] == "0"}
    frames = {int(row[0]): row for row in read_probe(cartridge)}
    # The first push reaches a sloped cave wall in the Mac reference. The last
    # sequence stays on the flat floor through the reversal and final coast.
    segments = ((727, 733, 782, "MNTRSH", 1.25), (785, 791, 898, "MNTRSH", .01),
                (792, 793, 912, "MNTLSH", .01), (795, 811, 918, "MNTLSH", .04))
    report = []
    for first, last, tick, name, limit in segments:
        errors = []
        for i in range(first, last+1):
            pose = poses[tick+2*(i-first)]
            frame = frames[i]
            variant = "1" if name == "MNTRSH" else "2"
            if pose["current"] != name or frame[8] != "1" or frame[10] != variant:
                raise ValueError(f"different leg clips at cartridge frame {i}")
            errors.append(abs(float(frame[9])-float(pose["current_frame"])))
        if max(errors) > limit:
            raise ValueError(f"stride phase drift in frames {first} through {last}: {max(errors)}")
        report.append(dict(first=first, last=last, native_tick=tick, max_frame_difference=max(errors)))
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("native_animation_csv", type=Path)
    parser.add_argument("cartridge_log", type=Path)
    args = parser.parse_args()
    print(json.dumps(compare(args.native_animation_csv, args.cartridge_log), indent=2))
