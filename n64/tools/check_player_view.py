"""Compare complete rendered-frame fingerprints from the paired Temple view probes."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re


FRAME = re.compile(
    r"MR64 player_view frame=(\d+) stage=([\d.]+) room=(\w+) "
    r"attack=(\d+) pose=(\d+) hash=([0-9a-f]{8})(?: jump=([\d.]+) kind=(\d+))?"
)


def read_probe(path):
    frames = []
    finished = False
    with path.open(errors="replace") as source:
        for line in source:
            match = FRAME.search(line)
            if match:
                frames.append(match.groups())
            if "MR64 DONE ok first-person view frames=532" in line:
                finished = True
    if not finished or [int(f[0]) for f in frames] != list(range(31, 532)):
        raise ValueError(f"incomplete Temple view run in {path}")
    return frames


def compare(reference, candidate):
    expected = read_probe(reference)
    actual = read_probe(candidate)
    for baseline, tested in zip(expected, actual):
        if baseline != tested:
            raise ValueError(f"frame {baseline[0]} differs: {baseline[1:]} vs {tested[1:]}")
    rooms = Counter(f[2] for f in actual)
    poses = Counter(f[4] for f in actual if f[3] != "0")
    expected_poses = {"0", "1", "2", "3"}
    if actual[0][6] is not None:
        expected_poses.add("4")
        if not any(f[6] and float(f[6]) > 0 and f[7] == "1" and f[3] != "0" for f in actual):
            raise ValueError("missing simultaneous jump and punch")
    if set(rooms) != {"CANNY", "FUNNEL", "NGCAVE"} or set(poses) != expected_poses:
        raise ValueError("missing opening rooms or strike variants")
    return {"matched_frames": len(actual), "rooms": rooms, "active_strike_frames": poses}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path)
    parser.add_argument("candidate", type=Path)
    args = parser.parse_args()
    print(json.dumps(compare(args.reference, args.candidate), indent=2))
