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


def verify(sim, assets, note, recording, trace, generation, exit_room):
    raw = recording.read_bytes()
    if len(raw) < 12 or raw[:8] != b"MR64RP01":
        raise ValueError("expected a complete MR64 controller recording")
    count, = struct.unpack_from(">I", raw, 8)
    if len(raw) != 12 + 6 * count or not 1 <= generation <= count:
        raise ValueError("invalid recording length or save generation")
    data = note.read_bytes()
    with tempfile.TemporaryFile(mode="w+") as keys, tempfile.TemporaryFile(mode="w+") as states:
        for dt, held in struct.iter_unpack(">fH", raw[12 + (generation - 1) * 6:]):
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
            expected = itertools.islice(reference, generation - 1, None)
            last = None
            for tick, (before, after) in enumerate(zip(expected, actual, strict=True), generation):
                if int(before["tick"]) != tick:
                    raise ValueError(f"unexpected historical tick at {tick}")
                for field in fields:
                    if before[field] != after[field]:
                        raise ValueError(f"tick {tick} {field}: expected {before[field]}, got {after[field]}")
                last = after
            if last is None or int(last["tick"]) != count + 1:
                raise ValueError("trace length differs from the controller recording")
            if last["state"] != "4" or last["room"] != exit_room:
                raise ValueError("recording did not end at the expected stage exit")
            return dict(inputs=count + 1 - generation, historical_fields=len(fields),
                        exit=exit_room, score=int(last["score"]), generation=generation,
                        note_bytes=len(data), crc=f"{zlib.crc32(data):08x}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for argument in ("sim", "assets", "note", "recording", "trace"):
        parser.add_argument(argument, type=Path)
    parser.add_argument("generation", type=int)
    parser.add_argument("exit_room")
    args = parser.parse_args()
    print(json.dumps(verify(**vars(args)), indent=2))
