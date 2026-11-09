#!/usr/bin/env python3
"""Read or compare retail U.S. V1.29W player saves without changing them."""

import argparse
import hashlib
import json
from pathlib import Path
import struct


PROFILE_SIZE = 0x982
STAGE_COUNT = 20
STAGE_SIZE = 0x51
SETTINGS_OFFSET = 0x658
SETTINGS_SIZE = 0x38
CHECKPOINT_OFFSET = 0x78e
CHECKPOINT_SIZE = 0x19


def read_profile(path):
    with path.open("rb") as file:
        data = file.read(PROFILE_SIZE + 1)
    if len(data) != PROFILE_SIZE:
        raise ValueError(f"{path}: expected a {PROFILE_SIZE}-byte retail V1.29W player save")
    return data


def inspect(data):
    stages = []
    for index in range(STAGE_COUNT):
        start = 4 + STAGE_SIZE * index
        checkpoint = CHECKPOINT_OFFSET + CHECKPOINT_SIZE * index
        score, found, total, killed, enemy_total, elapsed = struct.unpack_from(
            "<6i", data, checkpoint
        )
        flags = data[checkpoint + 0x18]
        stages.append({
            "index": index,
            "best_score": struct.unpack_from("<i", data, start + 0x30)[0],
            "best_time_raw": struct.unpack_from("<i", data, start + 0x34)[0],
            "bonus_state_raw": data[start + 0x48],
            "best_treasure_percent": struct.unpack_from("<i", data, start + 0x4d)[0],
            "boss_start": {
                "available": bool(flags & 1), "flags_raw": flags, "score": score,
                "treasures_found": found, "treasure_total": total, "enemies_killed": killed,
                "enemy_total": enemy_total, "elapsed_time_raw": elapsed,
            },
        })
    return {
        "sha256": hashlib.sha256(data).hexdigest(),
        "size": len(data),
        "highest_unlocked_stage_index": struct.unpack_from("<I", data)[0],
        "stages": stages,
        "settings_sha256": hashlib.sha256(
            data[SETTINGS_OFFSET:SETTINGS_OFFSET + SETTINGS_SIZE]
        ).hexdigest(),
    }


def changed_ranges(before, after):
    ranges = []
    start = None
    for index, (old, new) in enumerate(zip(before, after)):
        if old != new:
            if start is None:
                start = index
        elif start is not None:
            ranges.append({"offset": start, "length": index - start})
            start = None
    if start is not None:
        ranges.append({"offset": start, "length": len(before) - start})
    return ranges


def compare(before, after):
    old, new = inspect(before), inspect(after)
    stages = []
    for a, b in zip(old["stages"], new["stages"]):
        delta = {key: {"before": a[key], "after": b[key]} for key in a if a[key] != b[key]}
        if delta:
            stages.append({"index": a["index"], "changed_fields": delta})
    return {
        "highest_unlocked_stage_index": {
            "before": old["highest_unlocked_stage_index"],
            "after": new["highest_unlocked_stage_index"],
        },
        "changed_stage_fields": stages,
        "changed_byte_ranges": changed_ranges(before, after),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path, help="player save to inspect")
    parser.add_argument("after", type=Path, nargs="?", help="optional second save to compare")
    args = parser.parse_args()
    try:
        before = read_profile(args.before)
        report = {"before": {"path": str(args.before), **inspect(before)}}
        if args.after is not None:
            after = read_profile(args.after)
            report["after"] = {"path": str(args.after), **inspect(after)}
            report["comparison"] = compare(before, after)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"profile audit: {exc}\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
