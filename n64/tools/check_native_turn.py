"""Check Temple's stationary turn reference from the temple_turn_view input fixture."""
import argparse
import csv
from pathlib import Path


def check(trace, campaign=None):
    with trace.open() as stream:
        poses = {int(row["tick"]): (row["current"], float(row["current_frame"]))
                 for row in csv.DictReader(stream)
                 if row["id"] == "PLAYER_LEGS" and row["node"] == "0"}
    yaw = None
    if campaign:
        with campaign.open() as stream:
            yaw = {int(row["tick"]): float(row["yaw"]) for row in csv.DictReader(stream)}
    for first, last, clip in ((391, 425, "MNTRSH"), (461, 495, "MNTLSH"), (531, 540, "MNTRSH")):
        for tick in (first - 1, last + 1):
            if poses[tick][0] not in ("MNTRSTAN", "MNTLSTAN"):
                raise ValueError(f"expected a standing pose at tick {tick}")
        for tick in range(first, last + 1):
            name, frame = poses[tick]
            expected = ((tick - first + 1) * .96) % 20.999
            if name != clip or abs(frame - expected) > .001:
                raise ValueError(f"unexpected turn at tick {tick}: {name} frame {frame}")
        for tick in range(last+1, last+5):
            if poses[tick][0] != "MNTLSTAN" or abs(poses[tick][1] - poses[last+1][1]) > .001:
                raise ValueError(f"resting foot changed during yaw coast at tick {tick}")
        if yaw is not None and abs(yaw[last+1] - yaw[last+2]) < .001:
            raise ValueError(f"turn release lacks camera movement at tick {last+2}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("animation_csv", type=Path)
    parser.add_argument("--campaign", type=Path, help="check that yaw coasts on each release")
    args = parser.parse_args()
    check(args.animation_csv, args.campaign)
    print("Matched 80 turning ticks, three releases and the held reversal")
