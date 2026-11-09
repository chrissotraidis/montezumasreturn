#!/usr/bin/env python3
"""Probe each original retail level through the native host's command line.

A passing render probe proves entry and frames, not a complete playthrough.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.formats.wpr import WprArchive


ARCHIVE_NAME = re.compile(r"^[a-zA-Z0-9_]{1,8}$")
OPEN = re.compile(r'file: open "[^"]+" -> "([^"]+)"')
CAP = re.compile(r"(?:frame|wall-clock) cap reached")
BLOCK = re.compile(
    r"unsupported import|untranslated|recomp_region_missing|unexpected guest return|"
    r"abort from the runtime|MessageBoxA: \[graceful_exit"
)


def parse_campaign(path: Path) -> list[tuple[str, str, str]]:
    rows = []
    for line in path.read_text(encoding="ascii").replace("\x1a", "").splitlines():
        if not line.strip():
            continue
        level, title, bonus, *_ = line.split()
        if not all(ARCHIVE_NAME.fullmatch(token) for token in (level, bonus)):
            raise ValueError(f"invalid campaign identifiers: {level!r}, {bonus!r}")
        rows.append((level, title.replace("x", " "), bonus))
    return rows


def render_metadata(frame: Path) -> dict:
    raw = frame.read_bytes()
    magic, dimensions, depth, pixels = raw.split(b"\n", 3)
    if magic != b"P6" or depth != b"255":
        raise ValueError(f"unexpected screenshot format: {frame}")
    w, h = map(int, dimensions.split())
    if w <= 0 or h <= 0 or len(pixels) != w * h * 3:
        raise ValueError(f"unexpected screenshot dimensions: {frame}")
    colors = {pixels[i:i + 3] for i in range(0, len(pixels), 3)}
    return {
        "name": frame.name,
        "width": w,
        "height": h,
        "colors": len(colors),
        "sha256": hashlib.sha256(raw).hexdigest(),
    }


def stage_data(source: Path, output: Path) -> Path:
    play = output / "data"
    subprocess.run(["cp", "-cR", str(source), str(play)], check=True)
    cfg = next((path for path in play.iterdir() if path.name.lower() == "monte.cfg"), None)
    if cfg is None:
        raise ValueError("the supplied DATA tree has no Monte.cfg")
    raw = cfg.read_bytes()
    if b"FMV=ON\r\n" not in raw:
        raise ValueError("expected the original retail Monte.cfg for the staged FMV-off probe")
    cfg.write_bytes(raw.replace(b"FMV=ON\r\n", b"FMV=OFF\r\n"))
    return play


def run_level(binary: Path, play: Path, directory: Path, archive: Path, level: str,
              title: str, seconds: int, frame_cap: int) -> dict:
    directory.mkdir()
    profile = directory / "profile"
    profile.mkdir()
    env = dict(os.environ)
    for variable in ("RECOMP_INPUT_SCRIPT", "RECOMP_PIN_CLOCK", "RECOMP_NO_ACTIVATE",
                     "RECOMP_TRACE_IMPORTS", "RECOMP_HOST_AUDIO_CAPTURE"):
        env.pop(variable, None)
    env.update(
        RECOMP_EXE=str(play / "wmonte.exe"),
        RECOMP_PROFILE_DIR=str(profile),
        RECOMP_GUEST_ARGS=f"-w{archive.name} {level}",
        RECOMP_FRAMES=str(directory),
        RECOMP_FRAME_EVERY=str(max(1, frame_cap // 3)),
        RECOMP_MAX_FRAMES=str(frame_cap),
        RECOMP_MAX_SECONDS=str(seconds),
        RECOMP_TRACE_FILES="1",
        RECOMP_LOG="1",
    )
    log = directory / "run.log"
    binary_digest = hashlib.sha256(binary.read_bytes()).hexdigest()
    with log.open("xb") as out:
        exit_code = subprocess.run(
            [sys.executable, str(ROOT / "scripts/run_native.py"), "--binary", str(binary)],
            cwd=ROOT, env=env, stdout=out, stderr=subprocess.STDOUT,
        ).returncode
    reached_cap = False
    first_problem = None
    opened = set()
    with log.open(encoding="latin-1") as file:
        for line in file:
            if CAP.search(line):
                reached_cap = True
            if first_problem is None and BLOCK.search(line):
                first_problem = {"after_cap": reached_cap, "text": line.strip()}
            match = OPEN.search(line)
            if match and match[1].lower().endswith(".wpr"):
                opened.add(Path(match[1]).name.lower())
    if hashlib.sha256(binary.read_bytes()).hexdigest() != binary_digest:
        raise ValueError("native executable changed during level probe")
    guest_log = profile / "errfile.txt"
    args_confirmed = False
    if guest_log.is_file():
        record = guest_log.read_text(encoding="latin-1")
        args_confirmed = f"1. '-w{archive.name}'\n2. '{level}'\n" in record
    frames = [render_metadata(p) for p in sorted(directory.glob("frame_*.ppm"))]
    valid = [f for f in frames if f["width"] == 320 and f["height"] == 200 and f["colors"] > 16]
    archive_loaded = archive.name.lower() in opened
    verdict = "rendered" if args_confirmed and archive_loaded and valid and (
        first_problem is None or first_problem["after_cap"]
    ) else "partial" if archive_loaded else "unverified"
    return {
        "level": level,
        "title": title,
        "archive": archive.name,
        "archive_sha256": hashlib.sha256(archive.read_bytes()).hexdigest(),
        "opened_archives": sorted(opened),
        "native_binary_sha256": binary_digest,
        "guest_arguments_confirmed": args_confirmed,
        "render_probe": verdict,
        "native_exit_code": exit_code,
        "cap_reached": reached_cap,
        "first_problem": first_problem,
        "frames": frames,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="new directory below build/")
    parser.add_argument("--data", type=Path, default=ROOT / "local/retail-us/DATA")
    parser.add_argument("--binary", type=Path, default=ROOT / "build/native/recomp/recomp_headless")
    parser.add_argument("--case", action="append", help="limit to named original level (repeatable)")
    parser.add_argument("--include-alternates", action="store_true",
                        help="include additional LEV records in campaign archives")
    parser.add_argument("--seconds", type=int, default=10, help="per-level wall-clock capture bound")
    parser.add_argument("--frames", type=int, default=300, help="per-level frame capture bound")
    args = parser.parse_args()
    target = args.output.resolve()
    if (ROOT / "build") not in target.parents:
        parser.error("output must be below the ignored build/ tree")
    if args.frames < 3 or args.seconds < 1:
        parser.error("--frames must be at least 3 and --seconds must be positive")

    try:
        original = args.data.resolve(strict=True)
        campaign = parse_campaign(original / "monte.ga0")
        archives = {p.stem.lower(): p for p in original.iterdir() if p.suffix.lower() == ".wpr"}
        main_cases = []
        alternates = []
        for level, title, bonus in campaign:
            for name, label in ((level, title), (bonus, f"{title} — Bonus")):
                path = archives[name.lower()]
                level_names = [entry.name[:-4].lower() for entry in WprArchive.open(path).entries
                               if entry.name.endswith(".LEV")]
                if name.lower() not in level_names:
                    raise ValueError(f"no matching level definition for {name}")
                main_cases.append((path, name, label))
                alternates.extend((path, alternate, f"{label} — alternate")
                                  for alternate in level_names if alternate != name.lower())
        plan = main_cases + alternates if args.include_alternates else main_cases
        selected = {case.lower() for case in args.case} if args.case else None
        if selected and not selected <= {level.lower() for _, level, _ in plan}:
            raise ValueError("unknown level name in --case")
        target.mkdir(parents=True)
        play = stage_data(original, target)
        results = []
        for archive, level, title in plan:
            if selected and level.lower() not in selected:
                continue
            case = run_level(
                args.binary.resolve(strict=True), play, target / level.lower(),
                archive, level, title, args.seconds, args.frames,
            )
            results.append(case)
            (target / "report.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
            print(f"{level:8s} {case['render_probe']:10s} {title}", flush=True)
    except (KeyError, OSError, ValueError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"{parser.prog}: {exc}\n")
    return 0 if all(case["render_probe"] == "rendered" for case in results) else 1


if __name__ == "__main__":
    sys.exit(main())
