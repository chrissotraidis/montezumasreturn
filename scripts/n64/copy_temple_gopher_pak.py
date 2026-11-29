#!/usr/bin/env python3
"""Copy a Gopher64 v1.2.2 Controller Pak between compatible standalone Temple reviews."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import tempfile


def pak_name(review):
    manifest = json.loads((review / "manifest.json").read_text())
    rom = (review / "Temple-Demo.z64").read_bytes()
    digest = hashlib.sha256(rom).hexdigest()
    if (rom[:4] != bytes.fromhex("80371240") or rom[32:52].rstrip(b"\0 ") != b"Montezuma Temple"
            or manifest["sha256"] != digest or manifest["bytes"] != len(rom)):
        raise ValueError("review must contain the verified big-endian standalone Temple ROM")
    save_id = manifest["asset_sha256"]["saveid.bin"]
    return "Montezuma Temple-" + digest.upper() + ".mpk", save_id


def copy_pak(old_review, new_review, old_saves, new_saves):
    old_name, old_id = pak_name(old_review)
    new_name, new_id = pak_name(new_review)
    if not old_id or old_id != new_id:
        raise ValueError("the two Temple builds have different save identities")
    data = (old_saves / old_name).read_bytes()
    if len(data) != 4 * 32768:
        raise ValueError("expected a Gopher64 four-port Controller Pak image")
    new_saves.mkdir(parents=True, exist_ok=True)
    destination = new_saves / new_name
    return write_new_pak(destination, data)


def write_new_pak(destination, data):
    # Link the finished copy into place atomically. Even an empty existing Pak belongs to its owner.
    with tempfile.NamedTemporaryFile(dir=destination.parent) as temporary:
        temporary.write(data)
        temporary.flush()
        os.fsync(temporary.fileno())
        os.link(temporary.name, destination)
    return destination


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("old_review", "new_review", "old_saves", "new_saves"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    try:
        print(copy_pak(args.old_review, args.new_review, args.old_saves, args.new_saves))
    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f"{error}\n")
