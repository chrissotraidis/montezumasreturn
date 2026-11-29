"""Compare complete rendered-frame fingerprints from the paired Temple view probes."""
import argparse
import csv
from collections import Counter
import json
from pathlib import Path
import re


FRAME = re.compile(
    r"MR64 player_view frame=(\d+) stage=([\d.]+) room=(\w+) "
    r"attack=(\d+) pose=(\d+) hash=([0-9a-f]{8})(?: jump=([\d.]+) kind=(\d+))?(?: walking=([01]) stride=([\d.]+))?(?: shuffle=([0-4]))?"
)


def read_probe(path):
    frames = []
    end = 0
    with path.open(errors="replace") as source:
        for line in source:
            match = FRAME.search(line)
            if match:
                frames.append(match.groups())
            done = re.search(r"MR64 DONE ok first-person view frames=(\d+)", line)
            if done:
                end = int(done[1])
    if end not in (532, 632, 722, 822, 962) or [int(f[0]) for f in frames] != list(range(31, end)):
        raise ValueError(f"incomplete Temple view run in {path}")
    return frames


def compare(reference, candidate, diagonal_native=None, hidden=None):
    expected = read_probe(reference)
    actual = read_probe(candidate)
    if len(expected) != len(actual):
        raise ValueError("different Temple view run lengths")
    for baseline, tested in zip(expected, actual):
        if baseline != tested:
            raise ValueError(f"frame {baseline[0]} differs: {baseline[1:]} vs {tested[1:]}")
    resting = any(f[10] in ("3", "4") for f in actual)
    rooms = Counter(f[2] for f in actual)
    poses = Counter(f[4] for f in actual if f[3] != "0")
    expected_poses = {"0", "1", "2", "3"}
    if actual[0][6] is not None:
        expected_poses.add("4")
        if not any(f[6] and float(f[6]) > 0 and f[7] == "1" and f[3] != "0" for f in actual):
            raise ValueError("missing simultaneous jump and punch")
    if set(rooms) != {"CANNY", "FUNNEL", "NGCAVE"} or set(poses) != expected_poses:
        raise ValueError("missing opening rooms or strike variants")
    report = {"matched_frames": len(actual), "rooms": rooms, "active_strike_frames": poses}
    if len(actual) >= 601:
        # Compare consecutive full-speed strides, including a wrap in each direction.
        for start, stop, direction in ((558, 571, 1), (596, 602, -1)):
            samples = [f for f in actual if start <= int(f[0]) <= stop]
            if any(f[8] != "1" for f in samples):
                raise ValueError("missing forward or reverse walk")
            deltas = [direction*(float(b[9])-float(a[9])) for a,b in zip(samples,samples[1:])]
            if any(abs(delta % 38.999 - 1.6) > .002 for delta in deltas):
                raise ValueError("walking animation diverged from native full-speed stride")
        report["walking_frames"] = sum(f[8] == "1" for f in actual)
    if len(actual) >= 691:
        for first, last, variant in ((642, 674, "1"), (692, 716, "2")):
            samples = [r for r in actual if first <= int(r[0]) <= last]
            if abs(float(samples[0][9])-.96) > .002 or any(r[8] != "1" or r[10] != variant for r in samples):
                raise ValueError("incorrect stationary turn or held reversal")
            for a, b in zip(samples, samples[1:]):
                if abs((float(b[9])-float(a[9])) % 20.999 - .96) > .002:
                    raise ValueError("shuffle phase differs from native cadence")
        if any(r[8] != "0" for r in actual if 675 <= int(r[0]) <= 691 or 717 <= int(r[0]) <= 721):
            raise ValueError("shuffle continued after release")
        report["shuffle_frames"] = sum(r[10] in ("1", "2") for r in actual)
    if len(actual) >= 791:
        # Each interval includes the coast after release. The last left press
        # reverses a right slide and passes through rest before moving left.
        intervals = ((727, 745, "1"), (755, 771, "2"), (785, 791, "1"),
                     (792, 793, "2"), (795, 811, "2"))
        for row in actual:
            frame = int(row[0])
            if not 722 <= frame <= 821:
                continue
            variant = next((v for first, last, v in intervals if first <= frame <= last), "0")
            expected_variants = {variant} if variant != "0" or not resting else {"0", "4"}
            if row[10] not in expected_variants or (row[8] == "1") != (variant != "0"):
                raise ValueError(f"incorrect strafe or release at frame {frame}")
        report["strafe_frames"] = sum(last-first+1 for first, last, _ in intervals)
    if len(actual) == 931:
        states = {int(row[0]): row for row in actual}
        for start, foot in ((832, "4"), (864, "3"), (896, "4"), (928, "3")):
            for frame in range(start, start+32):
                row = states[frame]
                moving = frame < start+18
                if row[10] != ("0" if moving or not resting else foot) or row[8] != ("1" if moving else "0"):
                    raise ValueError(f"wrong diagonal gait at frame {frame}")
                if resting and not moving:
                    target = min(.96 + (frame-start-18)*1.92, 9.6)
                    if abs(float(row[9])-target) > .002:
                        raise ValueError(f"wrong settling frame at {frame}")
        if resting:
            report["diagonal_rest_frames"] = 56
        report["diagonal_frames"] = 72
    if diagonal_native:
        if len(actual) != 931:
            raise ValueError("diagonal comparison requires the four-direction cartridge route")
        with diagonal_native.open() as stream:
            poses = {int(r["tick"]): r for r in csv.DictReader(stream)
                     if r["id"] == "PLAYER_LEGS" and r["node"] == "0"}
        gaps = []
        for first, tick in ((832, 782), (864, 846), (896, 910), (928, 974)):
            errors = []
            for i in range(18):
                pose = poses[tick+2*i]
                if pose["current"] != "MNTWALK":
                    raise ValueError(f"unexpected original pose at tick {tick+2*i}")
                diff = abs(float(pose["current_frame"])-float(states[first+i][9]))
                errors.append(min(diff, 38.999-diff))
            gaps.append(max(errors))
        # The native forward-right path reaches the cave slope first.
        if gaps[0] > 2.3 or max(gaps[1:]) > .05:
            raise ValueError(f"diagonal stride differs from the native reference: {gaps}")
        report["diagonal_phase_errors"] = gaps
    if hidden:
        invisible = read_probe(hidden)
        if len(invisible) != len(actual) or len(actual) < 691:
            raise ValueError("missing paired turn-release captures")
        if any(a[:5]+a[6:] != b[:5]+b[6:] for a, b in zip(actual, invisible)):
            raise ValueError("hidden and visible player traces differ")
        release_frames = [int(a[0]) for a in actual if 675 <= int(a[0]) <= 691 or 717 <= int(a[0]) <= 721]
        for frame in release_frames:
            shown, omitted = actual[frame-31], invisible[frame-31]
            if shown[8] != "0" or shown[10] != "4" or shown[5] == omitted[5]:
                raise ValueError(f"missing resting foot after turn at frame {frame}")
        report["visible_turn_release_frames"] = len(release_frames)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--diagonal-native", type=Path, help="16 ms diagonal animation CSV")
    parser.add_argument("--hidden", type=Path, help="verify visible boots immediately after releasing both turns")
    args = parser.parse_args()
    print(json.dumps(compare(args.reference, args.candidate, args.diagonal_native, args.hidden), indent=2))
