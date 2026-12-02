"""Reopen an earned Pak note and compare the original controller tail with its host trace."""
import argparse
import csv
import itertools
import json
import os
from pathlib import Path
import struct
import subprocess
import tempfile
import zlib

from sim_feedback import ACTION_BITS


def verify(sim, assets, note, recording, trace, generation, exit_room, opening_turn=False):
    raw = recording.read_bytes()
    if len(raw) < 12 or raw[:8] != b"MR64RP01":
        raise ValueError("expected a complete MR64 controller recording")
    count, = struct.unpack_from(">I", raw, 8)
    if len(raw) != 12 + 6 * count or not 1 <= generation <= count:
        raise ValueError("invalid recording length or save generation")
    # The map-transfer cartridge saves after 30 inputs, in generation one.
    # Its right turn can be undone during the neutral opening of these routes.
    skip = 30 if opening_turn else generation - 1
    if opening_turn and (generation != 1 or count <= 49 or
                         any(held or abs(dt - .016) > 1e-8
                             for dt, held in struct.iter_unpack(">fH", raw[12:12 + 49 * 6]))):
        raise ValueError("expected a generation-one note and a neutral 16 ms opening")
    data = note.read_bytes()
    with tempfile.TemporaryFile(mode="w+") as keys, tempfile.TemporaryFile(mode="w+") as states:
        for index, (dt, held) in enumerate(struct.iter_unpack(">fH", raw[12 + skip * 6:])):
            if opening_turn and index < 12:
                held |= 1 << 2  # N64 replay action LEFT
            mask = sum(1 << index for index, bit in enumerate(ACTION_BITS) if held & (1 << bit))
            keys.write(f"{mask:x} {dt:.9g}\n")
        keys.write("STOP\n")
        keys.seek(0)
        env = dict(os.environ, MR64_LEVEL_NAME=assets.name, MR64_START_FIRST="1",
                   MR64_SNAPSHOT_IMPORT=str(note), MR64_ENTITY_NAMES="PLAYER")
        run = subprocess.run([sim, assets / "level.bin", recording, "feedback"], stdin=keys,
                             stdout=states, stderr=subprocess.PIPE, env=env, text=True, check=True)
        marker = f"MR64 cold snapshot tick={generation} bytes={len(data)}"
        if marker not in run.stderr.splitlines():
            raise ValueError("simulator did not report loading the supplied note")
        states.seek(0)
        actual = csv.DictReader(line for line in states if line.startswith("tick,") or line[:1].isdigit())
        with trace.open(newline="") as oracle:
            reference = csv.DictReader(oracle)
            fields = reference.fieldnames
            if not fields or not set(fields).issubset(actual.fieldnames or ()):
                raise ValueError("current trace lacks historical fields")
            expected = itertools.islice(reference, skip, None)
            last = None
            for tick, (before, after) in enumerate(zip(expected, actual, strict=True), skip + 1):
                if int(before["tick"]) != tick or int(after["tick"]) != generation + tick - skip - 1:
                    raise ValueError(f"unexpected historical tick at {tick}")
                if opening_turn and tick == skip + 1:
                    difference = float(after["yaw"]) - float(before["yaw"])
                    if after["stage_seconds"] != "0.480000" or abs(difference - .41774) > .00001:
                        raise ValueError("expected the opening saved after the original right turn")
                for field in fields:
                    if field == "tick" or (opening_turn and field == "yaw" and tick < skip + 20):
                        continue
                    if before[field] != after[field]:
                        raise ValueError(f"tick {tick} {field}: expected {before[field]}, got {after[field]}")
                last = after
            if last is None or int(last["tick"]) != generation + count - skip:
                raise ValueError("trace length differs from the controller recording")
            if last["state"] != "4" or last["room"] != exit_room:
                raise ValueError("recording did not end at the expected stage exit")
            return dict(inputs=count - skip, historical_fields=len(fields),
                        exit=exit_room, score=int(last["score"]), generation=generation,
                        note_bytes=len(data), crc=f"{zlib.crc32(data):08x}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for argument in ("sim", "assets", "note", "recording", "trace"):
        parser.add_argument(argument, type=Path)
    parser.add_argument("generation", type=int)
    parser.add_argument("exit_room")
    parser.add_argument("--opening-turn", action="store_true",
                        help="undo the map-transfer right turn before the fresh-start recording")
    args = parser.parse_args()
    print(json.dumps(verify(**vars(args)), indent=2))
