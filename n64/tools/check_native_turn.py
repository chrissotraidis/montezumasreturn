"""Check Temple's stationary turn reference from the temple_turn_view input fixture."""
import argparse
import csv
from pathlib import Path


def check(trace):
    with trace.open() as stream:
        poses = {int(row["tick"]): (row["current"], float(row["current_frame"]))
                 for row in csv.DictReader(stream)
                 if row["id"] == "PLAYER_LEGS" and row["node"] == "0"}
    for first, last, clip in ((391, 425, "MNTRSH"), (461, 495, "MNTLSH"), (531, 540, "MNTRSH")):
        for tick in (first - 1, last + 1):
            if poses[tick][0] not in ("MNTRSTAN", "MNTLSTAN"):
                raise ValueError(f"expected a standing pose at tick {tick}")
        for tick in range(first, last + 1):
            name, frame = poses[tick]
            expected = ((tick - first + 1) * .96) % 20.999
            if name != clip or abs(frame - expected) > .001:
                raise ValueError(f"unexpected turn at tick {tick}: {name} frame {frame}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("animation_csv", type=Path)
    check(parser.parse_args().animation_csv)
    print("Matched 80 turning ticks, both releases and the held reversal")
