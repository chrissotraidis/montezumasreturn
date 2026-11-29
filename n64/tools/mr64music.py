"""Pre-render room XMIDI into streamed WAV64 music; all outputs stay private."""
from contextlib import contextmanager
from fcntl import LOCK_EX, flock
import hashlib
import json
import os
import re
from pathlib import Path
import shutil
import struct
import subprocess

from src.formats import script
from xmidi import parse

ROOT = Path(__file__).resolve().parents[2]
CODEC = "ulc,mode=cbr,bitrate=32"
GAIN_DB = -18
RENDER_FLAGS = ["-std=c11", "-O2", "-ffp-contract=off"]


def _sha(data):
    return hashlib.sha256(data).hexdigest()


@contextmanager
def audio_cache_lock(directory):
    # Independent cartridge builds share each content-addressed audio entry.
    with (directory / ".lock").open("a+b") as lock:
        flock(lock, LOCK_EX)
        yield


def music_tools():
    toolkit = ROOT / "local/tools/recomp-toolkit"
    font = toolkit / "third_party/soundfonts/generaluser-gs/GeneralUser-GS.sf2"
    tsf = toolkit / "third_party/tsf/tsf.h"
    renderer = ROOT / "n64/tools/render_midi.c"
    audioconv = Path(os.environ.get("N64_INST", ROOT / "local/n64/sdk")) / "bin/audioconv64"
    dependencies = {str(p.relative_to(ROOT)): _sha(p.read_bytes())
                    for p in (font, tsf, renderer)}
    # Key the converter by its contents regardless of where the SDK is installed.
    dependencies["local/n64/sdk/bin/audioconv64"] = _sha(audioconv.read_bytes())
    config = dict(codec=CODEC, rate=24000, channels=1, gain_db=GAIN_DB, renderer_flags=RENDER_FLAGS,
                  dependencies=dependencies)
    cache = ROOT / "build/n64/music-cache" / _sha(json.dumps(config, sort_keys=True).encode())[:16]
    cache.mkdir(parents=True, exist_ok=True)
    executable = cache / "render_midi"
    with audio_cache_lock(cache):
        if not executable.exists():
            temporary = executable.with_suffix(".tmp")
            subprocess.run(["clang", *RENDER_FLAGS, "-I" + str(tsf.parent), str(renderer),
                            "-o", str(temporary), "-lm"], check=True)
            temporary.replace(executable)
    return config, cache, executable, font, audioconv


def convert_track(source, name, tools):
    _, cache, executable, font, audioconv = tools
    sequence = parse(source)
    events = sequence.binary()
    key = _sha(events)
    track = cache / key
    track.mkdir(exist_ok=True)
    wave64 = track / "music.wav64"
    stamp = track / "complete.json"
    with audio_cache_lock(track):
        valid = False
        if stamp.exists() and wave64.exists() and (track / "render.log").exists():
            try:
                valid = json.loads(stamp.read_text())["sha256"] == _sha(wave64.read_bytes())
            except (ValueError, KeyError):
                pass
        if not valid:
            (track / "events.bin").write_bytes(events)
            with (track / "render.log").open("w") as log:
                subprocess.run([str(executable), str(track / "events.bin"), str(font),
                                str(track / "music.wav"), "1", str(GAIN_DB)], stdout=log, check=True)
            with (track / "compress.log").open("w") as log:
                subprocess.run([str(audioconv), "--wav-compress", CODEC, "--wav-loop", "true",
                                "-o", str(track), str(track / "music.wav")], stdout=log, stderr=log, check=True)
            stamp.write_text(json.dumps(dict(sha256=_sha(wave64.read_bytes()))) + "\n")
    data = wave64.read_bytes()
    render_report = (track / "render.log").read_text().strip()
    clipping = re.search(r"\bclipped=(\d+)\b", render_report)
    if not clipping:
        raise ValueError(f"music PCM render has no report: {name}")
    report = dict(name=name, input_sha256=_sha(source), events_sha256=key,
                  events=len(sequence.events), seconds=sequence.ticks / 120,
                  wav64_bytes=len(data), wav64_sha256=_sha(data),
                  clipped=int(clipping[1]), render=render_report)
    return wave64, report


def compile_music(conv, dest):
    tools = music_tools()
    config = tools[0]

    descriptors, names = [], set()
    for room in conv.level.rooms:
        filename = room.name + ".RAT"
        commands = script.parse(conv.archive.read(filename).decode("latin-1")).find("rat_commands") if filename in conv.entries else None
        cue = None
        for command in (commands.children or []) if commands else []:
            if command.args and command.args[0].lower() == "sound":
                fields = command.args[1:]
                if not fields or len(fields) > 2:
                    raise ValueError(f"invalid room SOUND in {filename}")
                raw = fields[0].upper()
                name = raw.removesuffix("!")
                cue = (name, raw.endswith("!"), float(fields[1]) if len(fields) > 1 else 1.)
                if name != "NULL":
                    names.add(name)
        descriptors.append(cue)

    names = sorted(names)
    output = dest / "music"
    output.mkdir()
    tracks = []
    for index, name in enumerate(names):
        source = None
        for archive in conv.library.archives:
            try:
                source = archive.read(name)
                break
            except KeyError:
                pass
        if source is None:
            raise ValueError(f"room music not found: {name}")
        wave64, report = convert_track(source, name, tools)
        if report["clipped"]:
            raise ValueError(f"music PCM render clips: {name}: {report['render']}")
        shutil.copyfile(wave64, output / f"m{index:02d}.wav64")
        tracks.append(report)
    total = sum(t["wav64_bytes"] for t in tracks)
    if total > 20_000_000:
        raise ValueError(f"music exceeds the 20 MB full-game allocation: {total}")
    binary = bytearray(b"MR64MU01" + struct.pack(">HHI", len(descriptors), len(tracks), 0))
    for cue in descriptors:
        ident = -1 if cue is None else -2 if cue[0] == "NULL" else names.index(cue[0])
        binary += struct.pack(">hHf", ident, int(cue[1]) if cue else 0, cue[2] if cue else 1.)
    for track in tracks:
        binary += struct.pack(">16sfI", track["name"].encode(), track["seconds"], track["wav64_bytes"])
    (dest / "music.bin").write_bytes(binary)
    report = dict(config=config, tracks=tracks, streamed_bytes=total, metadata_bytes=len(binary),
                  music_budget_bytes=20_000_000)
    (dest / "music.json").write_text(json.dumps(report, indent=2) + "\n")
    return report
