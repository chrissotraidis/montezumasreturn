"""Capture matched Temple walks with the authored legs visible or above the camera."""
import argparse
import os
from pathlib import Path
import re
import struct
import sys
from types import SimpleNamespace
from unittest.mock import patch
import zlib

from inventory_inputs import ROOT
from verify_native_feedback import run_feedback

sys.path.insert(0, str(ROOT))
from scripts.fixtures.temple_diagonal_view import control as diagonal
from scripts.fixtures.temple_walk_view import control as walk
from scripts.fixtures.temple_strafe_view import control as strafe
from src.formats.wpr import BIT_REVERSE, GZIP_HEADER, HEADER_SIZE, RECORD_SIZE, WprArchive


def raise_legs(data):
    # This callback receives the newly cloned writable play directory.
    path = data / "main.wpr"
    source = path.read_bytes()
    archive = WprArchive(source)
    player = archive.read("PLAYER.OAT")
    raised, changes = re.subn(rb"(?m)^BODY_OFFSET [^\r\n]+", b"BODY_OFFSET 0 6 0", player)
    if changes != 1:
        raise ValueError("expected exactly one primary player body offset")
    raw = raised.translate(BIT_REVERSE)
    compressor = zlib.compressobj(9, zlib.DEFLATED, -15)
    member = (GZIP_HEADER + compressor.compress(raw) + compressor.flush()
              + struct.pack("<II", zlib.crc32(raw), len(raw)))
    index = next(i for i, entry in enumerate(archive.entries) if entry.name == "PLAYER.OAT")
    entry = archive.entries[index]
    blob = bytearray(source[:entry.offset] + member + source[entry.offset+entry.compressed_size:])
    start = HEADER_SIZE + index * RECORD_SIZE
    encoded = blob[start:start+RECORD_SIZE]
    record = bytearray(b ^ i ^ 0x52 for i, b in enumerate(encoded[::-1].translate(BIT_REVERSE)))
    struct.pack_into("<II", record, 20, len(member), len(raw))
    blob[start:start+RECORD_SIZE] = bytes(b ^ i ^ 0x52 for i, b in enumerate(record)).translate(BIT_REVERSE)[::-1]
    if WprArchive(bytes(blob)).read("PLAYER.OAT") != raised:
        raise ValueError("private body-offset edit failed verification")
    path.write_bytes(blob)


def capture(output, control=walk):
    output = output.resolve()
    if ROOT / "build" not in output.parents:
        raise ValueError("choose a fresh directory below build")
    output.mkdir(parents=True)
    for name in ("visible", "raised"):
        folder = output / name
        last = -1

        def observe(frame):
            nonlocal last
            while (folder / f"frame_{last+1:04d}.ppm").exists():
                last += 1
            with (folder / "present.csv").open("a") as stream:
                print(frame.tick, last, sep=",", file=stream)
            return control(SimpleNamespace(tick=frame.tick//2))

        with patch.dict(os.environ, MONTE_ANIMATION_TRACE=str(folder / "animation.csv")):
            run_feedback(folder, observe, menu="", entity_ids="PLAYER", clock_step=8,
                         guest_args="-wt1.wpr t1", close_on_stop=True, seconds=60, frame_every=1,
                         prepare_private_data=raise_legs if name == "raised" else None)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    route = parser.add_mutually_exclusive_group()
    route.add_argument("--strafe", dest="control", action="store_const", const=strafe)
    route.add_argument("--diagonal", dest="control", action="store_const", const=diagonal)
    parser.set_defaults(control=walk)
    args = parser.parse_args()
    capture(args.output, args.control)
