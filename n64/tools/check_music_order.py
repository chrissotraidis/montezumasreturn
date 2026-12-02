#!/usr/bin/env python3
"""Check ROM room-music requests against the converted RAT cues and route."""
import argparse
import csv
import json
from pathlib import Path
import re
import struct
import sys

from check_chain_audio import STAGES


def stage_music_log(text, stage, inputs):
    index = STAGES.index(stage)
    start = f"MR64 campaign entered rom:/{stage}/ "
    end = f"MR64 chain audio stage={index} input={inputs} frames="
    if "MR64 chain audio stage=" not in text:
        # Earlier assembled diagnostics captured the last input's framebuffer
        # before the earned map transition, without per-stage mixer counters.
        end = f"MR64 chain image stage={index} input={inputs} frame="
    _, entry, section = text.partition(start)
    section, exit_marker, _ = section.partition(end)
    if not entry or not exit_marker or "MR64 campaign entered " in section:
        raise ValueError("missing normal campaign stage boundaries")
    if stage == "t1":
        # The title starts the opening track, then New Game resets it for play.
        title, marker, play = section.partition("MR64 menu new_game stage=0.000000 score=0")
        _, reset, opening = title.rpartition("MR64 effects reset\n")
        if not marker or not reset:
            raise ValueError("missing Temple New Game reset")
        section = opening + play
    return section


def check(assets, route, log, campaign_stage=None):
    manifest = json.loads((assets / "manifest.json").read_text())
    rooms = {row["room"].upper(): i for i, row in enumerate(manifest["rooms"])}
    data = (assets / "music.bin").read_bytes()
    if data[:8] != b"MR64MU01" or struct.unpack_from(">H", data, 8)[0] != len(rooms):
        raise ValueError("music/room metadata mismatch")
    cues = [struct.unpack_from(">h", data, 16 + 8 * i)[0] for i in range(len(rooms))]
    expected, actual = [], []
    expected_details, actual_details = [], []
    tracks = struct.unpack_from(">H", data, 10)[0]
    if len(data) != 16 + 8 * len(rooms) + 24 * tracks:
        raise ValueError("invalid room music table length")
    inputs = -1
    last_room, playing = -1, -1
    with route.open() as stream:
        for row in csv.DictReader(stream):
            inputs += 1
            if campaign_stage and row["level"] != campaign_stage:
                raise ValueError("host route belongs to a different campaign stage")
            room = rooms[row["room"].upper()]
            if room == last_room:
                continue
            last_room = room
            cue = cues[room]
            if cue == -1 or (cue >= 0 and cue == playing):
                continue
            if not -2 <= cue < tracks:
                raise ValueError("room cue is outside the track table")
            expected.append((room, cue))
            if cue >= 0:
                offset = 16 + 8 * len(rooms) + 24 * cue
                name = data[offset:offset+16].split(b"\0")[0].decode("ascii")
                volume = struct.unpack_from(">f", data, 20 + 8 * room)[0]
                expected_details.append((name, f"{volume:.4f}"))
            playing = -1 if cue == -2 else cue
    text = log.read_text()
    if campaign_stage:
        text = stage_music_log(text, campaign_stage, inputs)
    for line in text.splitlines():
        if not line.startswith("MR64 music room="):
            continue
        match = re.fullmatch(r"MR64 music room=(\d+) (?:track=(\d+) name=(\S+) volume=([\d.]+)|stop)", line)
        if not match:
            raise ValueError("malformed cartridge room music request")
        actual.append((int(match[1]), int(match[2]) if match[2] else -2))
        if match[2]:
            actual_details.append((match[3], match[4]))
    return dict(passed=actual == expected and expected_details == actual_details,
                expected=expected, actual=actual, expected_tracks=expected_details, actual_tracks=actual_details)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("assets", type=Path)
    parser.add_argument("route", type=Path)
    parser.add_argument("log", type=Path)
    parser.add_argument("--campaign-stage", choices=STAGES)
    args = parser.parse_args()
    result = check(args.assets, args.route, args.log, args.campaign_stage)
    print(json.dumps(result, indent=2))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
