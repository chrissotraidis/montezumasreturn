"""Prepare a cold Temple room pacing run, or check the completed cartridge sample."""
import argparse
import csv
import hashlib
import itertools
import json
import math
import os
from pathlib import Path
import re
import struct
import subprocess
import tempfile

from PIL import Image

from sim_feedback import ACTION_BITS


MAX_INPUTS = 1152
POSE = ("player_x", "player_y", "player_z", "yaw", "stage_seconds")


def prepare(out, sim, level, recording, trace, tick, room="AC", count=MAX_INPUTS):
    if not 8 <= count <= MAX_INPUTS or count % 2:
        raise ValueError("pacing input count must be even and between 8 and 1152")
    warm = min(128, (count // 8) * 2)
    raw = recording.read_bytes()
    if (raw[:8] != b"MR64RP01" or len(raw) < 12 or
            len(raw) != 12 + 6 * struct.unpack_from(">I", raw, 8)[0]):
        raise ValueError("invalid controller recording")
    with trace.open(newline="") as stream:
        rows = list(itertools.islice(csv.DictReader(stream), tick - 1, tick + count))
    if (len(rows) != count + 1 or any(int(r["tick"]) != tick + i or r["room"] != room
                                     for i, r in enumerate(rows))):
        raise ValueError(f"choose a complete {room} interval in the fresh-start host route")
    note = out / "notes" / "MR64.HB-TEMPLE.A"
    note.parent.mkdir()
    # MR64_PACING_LEVEL names another stage whose data sits in fs/t1.
    env = dict(os.environ, MR64_START_FIRST="1", MR64_LEVEL_NAME=os.environ.get("MR64_PACING_LEVEL", "t1"))
    check_pose = env.get("MR64_PLAYER_OPENING") == "1"
    with tempfile.TemporaryFile(mode="w+") as inputs, tempfile.TemporaryFile(mode="w+") as pose_log:
        tail = bytearray()
        start = None
        for i, (dt, held) in enumerate(struct.iter_unpack(">fH", raw[12:])):
            if i == tick - 1:
                start = inputs.tell()
            if i >= tick - 1:
                if abs(dt - .016) > 1e-8 or held & ~0x7ff:
                    raise ValueError("expected ordinary 16 ms controller inputs")
                tail.extend(struct.pack(">H", held))
            mask = sum(1 << bit for bit, action in enumerate(ACTION_BITS) if held & (1 << action))
            inputs.write(f"{mask:x} {dt:.9g}\n")
            if len(tail) == 2 * count:
                break
        if len(tail) != 2 * count:
            raise ValueError("room interval extends beyond the recording")
        inputs.write("STOP\n")
        inputs.seek(0)
        args = [sim, level, recording, "feedback"]
        subprocess.run(args, stdin=inputs, stdout=subprocess.DEVNULL, check=True,
                       env=dict(env, MR64_SNAPSHOT_EXPORT=str(note), MR64_SNAPSHOT_TICKS=str(tick)))
        inputs.seek(start)
        if check_pose:
            env["MR64_PLAYER_POSE_TRACE"] = "1"
        with subprocess.Popen(args, stdin=inputs, stdout=subprocess.PIPE, text=True,
                              stderr=pose_log if check_pose else None,
                              env=dict(env, MR64_SNAPSHOT_IMPORT=str(note))) as proc:
            current = csv.DictReader(line for line in proc.stdout if line.startswith("tick,") or line[:1].isdigit())
            for original, restored in zip(rows, current, strict=True):
                if restored != original:
                    raise ValueError(f"cold host differs at tick {original['tick']}")
            if proc.wait():
                pose_log.seek(0)
                raise ValueError("cold host replay failed: " + pose_log.read()[-500:])
        if check_pose:
            pose_log.seek(0)
            samples = {}
            for line in pose_log:
                match = re.fullmatch(r"MR64 player pose tick=(\d+) (.+)\n", line)
                if match and int(match[1]) - tick in (1, warm, count):
                    samples[int(match[1]) - tick] = match[2]
            if set(samples) != {1, warm, count}:
                raise ValueError("rebuild the host simulator with MR64_PLAYER_OPENING=1 for the playable profile")
            (out / "player-pose.json").write_text(json.dumps(samples))
    (out / "room.txt").write_text(room + "\n")
    (out / "fs/t1/ac-buttons.bin").write_bytes(tail)
    (out / "expected.json").write_text(json.dumps({i: [rows[i][f] for f in POSE] for i in (warm, count)}))


def check(out, log, captures=None, require_submission=False, catch_up=False, sections=False):
    if sections and not catch_up:
        raise ValueError("section measurements require the catch-up profile")
    text = re.sub(r"^mupen64plus: IS64: ", "", log.read_text(), flags=re.M)
    receipt = log.parent.parent / "result.json"
    if receipt.is_file():
        rom = Path(json.loads(receipt.read_text()).get("rom", "")).stem
        modes = {"n4_ac_pacing": (False, False), "n4_ac_catchup": (True, False),
                 "n4_ac_catchup_profile": (True, True)}
        if rom in modes and modes[rom] != (catch_up, sections):
            raise ValueError("requested timing mode differs from the recorded cartridge")
    expected = json.loads((out / "expected.json").read_text())
    warm, count = sorted(map(int, expected))
    samples = re.findall(r"^MR64 AC input=(\d+) pos=(\S+),(\S+),(\S+) yaw=(\S+) stage=(\S+)$", text, re.M)
    if [s[0] for s in samples] != [str(warm), str(count)]:
        raise ValueError("missing pacing window endpoints")
    for sample in samples:
        if not all(math.isfinite(float(value)) for value in sample[1:]):
            raise ValueError("nonfinite cartridge pose")
        if not catch_up and list(sample[1:]) != expected[sample[0]]:
            raise ValueError("cartridge pacing window differs from the cold host route")
    pose_file = out / "player-pose.json"
    poses = re.findall(r"^MR64 pacing pose input=(\d+) (.+)$", text, re.M)
    if poses and not pose_file.exists():
        raise ValueError("missing host player pose samples")
    if pose_file.exists():
        expected_poses = json.loads(pose_file.read_text())
        if [i for i, pose in poses] != ["1", str(warm), str(count)]:
            raise ValueError("missing cartridge player pose samples")
        if not catch_up and dict(poses) != expected_poses:
            raise ValueError("cartridge player pose differs from the cold host route")
    match = re.search(r"^MR64 AC frames=(\d+) elapsed_us=(\d+) fps=([\d.]+)$", text, re.M)
    if not match or "MR64 DONE ok AC pacing sample " not in text:
        raise ValueError("missing completed AC pacing interval")
    frames, elapsed = map(int, match.groups()[:2])
    if frames != (count - warm) // 2 or elapsed <= 0:
        raise ValueError("invalid AC frame or clock count")
    lighting = {}
    for room, hits, misses, shade, copy in re.findall(
            r"^MR64 AC light room=(\S+) hits=(\d+) misses=(\d+) shade_us=(\d+) copy_us=(\d+)$", text, re.M):
        if room in lighting:
            raise ValueError(f"repeated lighting counters for {room}")
        lighting[room] = dict(hits=int(hits), misses=int(misses), shade_us=int(shade), copy_us=int(copy))
    room_file = out / "room.txt"
    room = room_file.read_text().strip() if room_file.exists() else "AC"
    reported_rooms = re.findall(r"^MR64 pacing room=(\S+)$", text, re.M)
    if (room_file.exists() or reported_rooms) and reported_rooms != [room]:
        raise ValueError("cartridge measured a different room")
    measured = lighting.get(room)
    if measured is None or measured["hits"] + measured["misses"] != frames:
        raise ValueError(f"missing {room} lighting draws")
    submission = {}
    for name, visits, meshes, mesh_us, objects_us in re.findall(
            r"^MR64 AC submit room=(\S+) visits=(\d+) meshes=(\d+) mesh_us=(\d+) objects_us=(\d+)$", text, re.M):
        visits, meshes = int(visits), int(meshes)
        if name in submission or not (0 <= meshes <= visits <= frames) or visits == 0:
            raise ValueError(f"invalid room submission counts for {name}")
        submission[name] = dict(visits=visits, meshes=meshes, mesh_us=int(mesh_us), objects_us=int(objects_us))
    if submission or require_submission:
        if submission.get(room, {}).get("meshes") != frames:
            raise ValueError(f"missing {room} mesh submissions")
        for name, counters in lighting.items():
            if submission.get(name, {}).get("meshes") != counters["hits"] + counters["misses"]:
                raise ValueError(f"mesh submissions differ from lighting draws for {name}")
        if sum(row["mesh_us"] + row["objects_us"] for row in submission.values()) > elapsed:
            raise ValueError("room submission time exceeds measured interval")
    capture = re.search(r"^MR64 AC final_frame=(\d+)$", text, re.M)
    if not capture:
        raise ValueError("missing final AC frame marker")
    with Image.open((captures or log.parent) / f"frame-{capture[1]}.png") as image:
        rgb = image.convert("RGB")
        if rgb.size != (320, 240) or rgb.getbbox() is None:
            raise ValueError("expected a visible 320 by 240 room frame")
        pixels = hashlib.sha256(rgb.tobytes()).hexdigest()
    measured_sections = {}
    activity = {}
    if sections:
        activity_rows = re.findall(r"^MR64 pacing samples=(\d+) rsp_active=(\d+) rdp_active=(\d+)$", text, re.M)
        if len(activity_rows) != 1:
            raise ValueError("missing measured graphics activity")
        samples, rsp, rdp = map(int, activity_rows[0])
        if not samples or max(rsp, rdp) > samples:
            raise ValueError("invalid measured graphics activity")
        activity = {"samples": samples, "rsp_active": rsp, "rdp_active": rdp}
        names = ("player events actors campaign animation effects music draw display scene hud "
                 "draw_audio completion_fence idle_audio particles factories").split()
        for name, calls, total in re.findall(r"^MR64 pacing section=(\w+) calls=(\d+) total_us=(\d+)$", text, re.M):
            if name in measured_sections:
                raise ValueError(f"repeated measured section {name}")
            measured_sections[name] = {"calls": int(calls), "total_us": int(total)}
        if list(measured_sections) != names or not measured_sections["scene"]["total_us"]:
            raise ValueError("missing measured catch-up section costs")
    return dict(**({"catch_up": True} if catch_up else {}), room=room, frames=frames, elapsed_us=elapsed, fps=frames*1000000/elapsed, lighting=lighting,
                **({"submission": submission} if submission else {}),
                **({"sections": measured_sections, "activity": activity} if sections else {}), final_rgb_sha256=pixels,
                meets_30_fps=frames*1000000 >= 30*elapsed)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    build = commands.add_parser("prepare")
    for name in ("out", "sim", "level", "recording", "trace"):
        build.add_argument(name, type=Path)
    build.add_argument("tick", type=int)
    build.add_argument("--room", default="AC")
    build.add_argument("--count", type=int, default=MAX_INPUTS, help="even input count for short room visits")
    audit = commands.add_parser("check")
    audit.add_argument("out", type=Path)
    audit.add_argument("log", type=Path)
    audit.add_argument("--captures", type=Path, help="decoded framebuffer directory (defaults to the log directory)")
    audit.add_argument("--require-submission", action="store_true", help="require per-room CPU submission counters")
    audit.add_argument("--catch-up", action="store_true", help="accept changed poses from merged player ticks")
    audit.add_argument("--sections", action="store_true", help="verify measured-interval CPU section counters")
    args = vars(parser.parse_args())
    if args.pop("command") == "prepare":
        prepare(**args)
    else:
        print(json.dumps(check(**args), indent=2))
