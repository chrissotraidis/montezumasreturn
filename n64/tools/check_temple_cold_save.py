"""Verify a new Temple save and a separate title load against ParaLLEl port one."""
import argparse
import csv
import json
from pathlib import Path
import re
import struct
import zlib


def once(pattern, log):
    # Some RetroArch configurations mirror identical guest messages to two streams.
    values = set(re.findall(pattern, log))
    if len(values) != 1:
        raise ValueError(f"expected one distinct result for {pattern}")
    return values.pop()


def check_neutral_play(trace, saved_clock, saved_position, after_load):
    # The feedback simulator interleaves entity diagnostics with player rows.
    with trace.open(newline="") as stream:
        rows = csv.DictReader(line for line in stream if line.startswith("tick,") or line[:1].isdigit())
        initial = next(rows, None)
        axes = ("player_x", "player_y", "player_z")
        if (not initial or initial["stage_seconds"] != saved_clock
                or tuple(initial[k] for k in axes) != tuple(f"{v:.6f}" for v in saved_position)):
            raise ValueError("host trace does not start at the saved position and clock")
        samples = set(re.findall(r"MR64 live fps=[\d.]+ stage=([\d.]+) pos=([-\d.]+),([-\d.]+),([-\d.]+) paused=0 hats=(\d+)", after_load))
        samples = {sample for sample in samples if float(sample[0]) > float(saved_clock)}
        if not samples:
            raise ValueError("missing running gameplay telemetry after cold load")
        matched = set()
        for row in rows:
            sample = (row["stage_seconds"], *(row[k] for k in axes), row["lives"])
            if sample in samples:
                matched.add(sample)
        if matched != samples:
            raise ValueError("post-load cartridge telemetry differs from the host continuation")
    return len(matched)


def check(first_log, cold_log, memory, neutral_host_trace=None, expected_strike_pose=None):
    first, cold = first_log.read_text(), cold_log.read_text()
    note = r"slot=([AB]) generation=(\d+) bytes=(\d+) "
    slot, generation, size, pages, crc = once("MR64 pak saved " + note + r"pages=(\d+) crc=([0-9a-f]{8})", first)
    if once("MR64 pak loaded " + note + r"crc=([0-9a-f]{8})", cold) != (slot, generation, size, crc):
        raise ValueError("loaded note differs from the saved note")
    clock = r" result=0 generation=(\d+) stage=([0-9]+\.[0-9]+)"
    saved = once("MR64 menu pak saving=1" + clock, first)
    restored = once("MR64 menu pak saving=0" + clock, cold)
    if saved != restored or saved[0] != generation or generation != "1" or float(saved[1]) <= 0:
        raise ValueError("expected the first generation and the same positive stage clock")
    sequence = ("MR64 menu screen=1 selection=0 stage=0.000000",
                "MR64 menu screen=1 selection=1 stage=0.000000", "MR64 pak loaded",
                "MR64 menu pak saving=0", f"MR64 menu screen=2 selection=0 stage={saved[1]}")
    remaining = cold
    for marker in sequence:
        _, found, remaining = remaining.partition(marker)
        if not found:
            raise ValueError(f"missing or unordered title load event: {marker}")
    if "MR64 pak saved" in cold:
        raise ValueError("expected a title load into play without another save")

    container = memory.read_bytes()
    if len(container) != 296960:
        raise ValueError("expected a ParaLLEl-N64 save RAM container")
    pak = container[2048:2048 + 32768]
    directory = [pak[i:i+32] for i in range(768, 1280, 32)]
    # The ordinary Temple notes use the MR64/HB namespace, TEMPLE name and A/B extension.
    name = bytes.fromhex("2d1e2629251e").ljust(16, b"\0")
    notes = [entry for entry in directory if entry[:6] == b"MR64HB" and entry[16:] == name
             and entry[12] == 0x1A + ord(slot) - ord("A")]
    if len(notes) != 1:
        raise ValueError("missing or duplicate Temple directory entry")
    page = int.from_bytes(notes[0][6:8], "big")
    seen = set()
    payload = bytearray()
    while page != 1:
        if page in seen or not 5 <= page < 128:
            raise ValueError("invalid Controller Pak page chain")
        seen.add(page)
        payload.extend(pak[page * 256:(page + 1) * 256])
        page = struct.unpack_from(">H", pak, 256 + page * 2)[0]
    length = int(size)
    if not 52 <= length <= len(payload):
        raise ValueError("snapshot length falls outside the allocated pages")
    # The cartridge computes this checksum with its four-byte field zeroed.
    header_crc = zlib.crc32(payload[:12])
    header_crc = zlib.crc32(bytes(4), header_crc)
    header_crc = zlib.crc32(payload[16:length], header_crc)
    if struct.unpack_from(">I", payload, 12)[0] != header_crc:
        raise ValueError("invalid snapshot header checksum")
    stored = length
    strike_pose = 0
    if (len(payload) >= stored + 8 and payload[stored:stored+3] == b"MRP"
            and 1 <= payload[stored+3] <= 4
            and struct.unpack_from(">I", payload, stored+4)[0] == zlib.crc32(payload[:stored+4])):
        strike_pose = payload[stored+3]
        stored += 8
    if expected_strike_pose is not None and strike_pose != expected_strike_pose:
        raise ValueError(f"expected strike pose {expected_strike_pose}, found {strike_pose}")
    motion = {}
    shuffle = 0
    if "MR64 pak shuffle=" in first or "MR64 pak shuffle=" in cold:
        pattern = r"MR64 pak shuffle=([12])\b"
        shuffle = int(once(pattern, first))
        if int(once(pattern, cold)) != shuffle:
            raise ValueError("shuffle direction differs after load")
    rest = 0
    if "MR64 pak resting foot=" in first or "MR64 pak resting foot=" in cold:
        pattern = r"MR64 pak resting foot=([34]) frame="
        rest = int(once(pattern, first))
        if int(once(pattern, cold)) != rest:
            raise ValueError("resting foot differs after load")
    for tag, key, magic, low, high in (
            ("jump seconds", "jump_pose_seconds", b"MRJ\0", 0, 1.25),
            ("walk frame", "walk_frame", b"MRW" + bytes([shuffle]), 0, 20.999 if shuffle else 38.999),
            (f"resting foot={rest} frame", "rest_frame", b"MRW" + bytes([rest]), 0, 10)):
        prefix = f"MR64 pak {tag}="
        if prefix not in first and prefix not in cold:
            continue
        pattern = re.escape(prefix) + r"([0-9]+\.[0-9]+)"
        value = once(pattern, first)
        if (motion or once(pattern, cold) != value or payload[stored:stored+4] != magic
                or len(payload) < stored + 12
                or struct.unpack_from(">I", payload, stored+8)[0] != zlib.crc32(payload[:stored+8])):
            raise ValueError(f"stored {tag} differs from its save/load receipts")
        number = struct.unpack_from(">f", payload, stored+4)[0]
        valid = low < number <= high if key == "jump_pose_seconds" else low <= number < high
        if not valid or f"{number:.9f}" != value:
            raise ValueError(f"invalid {tag} in the Pak")
        motion[key] = value
        stored += 12
    if rest:
        motion["resting_foot"] = "left" if rest == 4 else "right"
    if shuffle:
        if "walk_frame" not in motion:
            raise ValueError("missing shuffle frame")
        motion["shuffle"] = shuffle
    if len(seen) != int(pages) or len(seen) != (stored + 255) // 256:
        raise ValueError("note length differs from its allocation")
    if (payload[:8] != b"MR64SV05" or struct.unpack_from(">I", payload, 8)[0] != length
            or struct.unpack_from(">I", payload, 20)[0] != int(generation)
            or zlib.crc32(payload[:length]) != int(crc, 16)):
        raise ValueError("stored snapshot differs from the cartridge receipts")
    result = dict(slot=slot, generation=int(generation), bytes=length, pages=len(seen), crc=crc,
                  restored_stage_seconds=saved[1])
    if strike_pose:
        result["strike_pose"] = strike_pose
    result.update(motion)
    if stored != length:
        result["stored_bytes"] = stored
    if neutral_host_trace:
        # In MR64SV05 the first field after the 40-byte header is the player position.
        result["matched_running_samples"] = check_neutral_play(
            neutral_host_trace, saved[1], struct.unpack_from(">3f", payload, 40), remaining)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("first_log", "cold_log", "memory"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--neutral-host-trace", type=Path,
                        help="compare subsequent running positions and hats with a neutral host replay of this note")
    parser.add_argument("--expected-strike-pose", type=int, choices=range(5),
                        help="require a particular stored strike pose (4 for a stomp)")
    args = parser.parse_args()
    print(json.dumps(check(args.first_log, args.cold_log, args.memory, args.neutral_host_trace,
                           args.expected_strike_pose), indent=2))
