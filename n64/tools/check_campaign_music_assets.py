"""Check private campaign music against the retail room commands and source sequences."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.formats import script
from src.formats.temple import parse_level
from src.formats.wpr import WprArchive
from check_chain_audio import STAGES
from xmidi import parse as parse_xmidi


def room_cue(archive, room, entries):
    name = room.name + ".RAT"
    cue = (None, False, 1.)
    if name in entries:
        commands = script.parse(archive.read(name).decode("latin-1")).find("rat_commands")
        for command in (commands.children or []) if commands else []:
            if command.args and command.args[0].lower() == "sound":
                source = command.args[1].upper()
                gain = float(command.args[2]) if len(command.args) > 2 else 1.
                cue = (source.removesuffix("!"), source.endswith("!"), gain)
    return cue


def check_layout(build, layout, archive, main):
    converted = build / "converted" / layout
    staged = build / "staged" / layout
    rooms = parse_level(archive.read(layout.upper() + ".LEV"), unresolved_links=[]).rooms
    entries = {entry.name for entry in archive.entries}
    report = json.loads((converted / "music.json").read_text())
    data = (staged / "music.bin").read_bytes()
    if data[:8] != b"MR64MU01" or data != (converted / "music.bin").read_bytes():
        raise ValueError(f"{layout}: staged music metadata mismatch")
    count, tracks = struct.unpack_from(">HH", data, 8)
    if count != len(rooms) or tracks != len(report["tracks"]) or len(data) != 16 + 8*count + 24*tracks:
        raise ValueError(f"{layout}: music table dimensions differ")
    names = []
    for index, track in enumerate(report["tracks"]):
        name_field, duration, size = struct.unpack_from(">16sfI", data, 16 + 8*count + 24*index)
        name = name_field.rstrip(b"\0").decode("ascii")
        source = (archive if name in entries else main).read(name)
        encoded = (staged / "music" / f"m{index:02}.wav64").read_bytes()
        if (name != track["name"] or hashlib.sha256(source).hexdigest() != track["input_sha256"]
                or hashlib.sha256(parse_xmidi(source).binary()).hexdigest() != track["events_sha256"]
                or len(encoded) != size or size != track["wav64_bytes"]
                or hashlib.sha256(encoded).hexdigest() != track["wav64_sha256"]
                or struct.pack(">f", duration) != struct.pack(">f", track["seconds"])):
            raise ValueError(f"{layout}: track {index} differs from its conversion record")
        names.append(name)
    requested = 0
    for index, room in enumerate(rooms):
        cue, loop, gain = room_cue(archive, room, entries)
        track, flag, volume = struct.unpack_from(">hHf", data, 16 + 8*index)
        if not -2 <= track < tracks:
            raise ValueError(f"{layout}: invalid track in {room.name}")
        actual = names[track] if track >= 0 else "NULL" if track == -2 else None
        if (actual, flag, struct.pack(">f", volume)) != (cue, loop, struct.pack(">f", gain)):
            raise ValueError(f"{layout}: retail SOUND differs in {room.name}")
        requested += cue is not None
    return {"rooms": count, "sound_commands": requested, "tracks": tracks}


def check(build, retail, boss_starts):
    archives = {p.name.lower(): p for p in retail.glob("*") if p.suffix.lower() == ".wpr"}
    main = WprArchive.open(archives["main.wpr"])
    results = {}
    for stage in (*STAGES, *(f"bonus{i}" for i in range(1, 10))):
        archive = WprArchive.open(archives[stage + ".wpr"])
        results[stage] = check_layout(build, stage, archive, main)
        if boss_starts and stage in STAGES:
            results[stage + "x"] = check_layout(build, stage + "x", archive, main)
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("build", type=Path, help="campaign build containing converted and staged directories")
    parser.add_argument("retail", type=Path, help="private retail DATA directory")
    parser.add_argument("--boss-starts", action="store_true")
    args = parser.parse_args()
    print(json.dumps(check(args.build, args.retail, args.boss_starts), indent=2))
