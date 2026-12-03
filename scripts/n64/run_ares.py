#!/usr/bin/env python3
"""Run an N64 test ROM in ares with an isolated configuration.

The ROM reports over ISViewer (ares prints it in Homebrew mode):
  MR64 BEGIN <name> ...     start
  MR64FB BEGIN f w h bpp    framebuffer dump, full rows or 96-byte fragments
  MR64 DONE <result> ...    end of run; ares is then stopped
Every other line is kept in log.txt. Dumps become frame-<n>.png.
"""
from __future__ import annotations

import argparse
import fcntl
import json
import os
from pathlib import Path
import pty
import select
import shutil
import signal
import subprocess
import sys
import tempfile
import time

from PIL import Image

ARES = os.environ.get("MR64_ARES", "/Applications/ares.app/Contents/MacOS/ares")

SETTINGS = """General
  HomebrewMode: true
  NoFilePrompt: true
  AutoSaveMemory: false
Audio
  Driver: {audio}
Input
  Defocus: Allow
Boot
  Fast: true
Paths
  Saves: {saves}/
  Screenshots: {saves}/
Nintendo64
  ExpansionPak: {expansion_pak}
"""


def append_fragment(rows, width, height, bpp, fields):
    y, offset = map(int, fields[:2])
    chunk = fields[2]
    row = rows.get(y, "")
    if (not 0 <= y < height or offset * 2 != len(row) or
            len(chunk) != min(192, (width * bpp - offset) * 2) or not chunk):
        raise ValueError("missing, truncated or out-of-order framebuffer fragment")
    rows[y] = row + chunk


def decode(header: list[str], rows: dict[int, str], path: Path) -> None:
    _, width, height, bpp = (int(v) for v in header)
    if width<=0 or height<=0 or bpp not in (2,4):
        raise ValueError("invalid framebuffer dimensions or pixel size")
    if set(rows)!=set(range(height)):
        raise ValueError("missing or out-of-range framebuffer rows")
    for y in range(height):
        if len(rows[y])!=width*bpp*2 or any(c not in "0123456789abcdefABCDEF" for c in rows[y]):
            raise ValueError(f"invalid framebuffer row {y}")
    image = Image.new("RGB", (width, height))
    px = image.load()
    for y in range(height):
        data = bytes.fromhex(rows[y])
        for x in range(width):
            if bpp == 2:
                v = data[2 * x] << 8 | data[2 * x + 1]
                r, g, b = v >> 11 & 31, v >> 6 & 31, v >> 1 & 31
                px[x, y] = (r * 255 // 31, g * 255 // 31, b * 255 // 31)
            else:
                px[x, y] = tuple(data[4 * x:4 * x + 3])
    image.save(path)


def request_macos_quit(pid: int) -> bool:
    # Cocoa invokes ares's unload handler, which writes the Controller Pak.
    script = ('function run(args) { ObjC.import("AppKit"); '
              'return $.NSRunningApplication.runningApplicationWithProcessIdentifier('
              'Number(args[0])).terminate; }')
    try:
        reply = subprocess.run(["/usr/bin/osascript", "-l", "JavaScript", "-e", script, str(pid)],
                               capture_output=True, text=True, timeout=3)
    except (OSError, subprocess.TimeoutExpired):
        return False
    return reply.returncode == 0 and reply.stdout.strip() == "true"


def run(rom: Path, out: Path, timeout: float, audio: str, extra: list[str], video_sync=False,
        save_memory=False, save_dir=None, *, expansion_pak=True, quit_on_done=False) -> dict:
    # Verified in the pinned macOS ares v148 driver's UI. An unknown name is
    # retained in settings.bml even when the live backend falls back to None,
    # so reading that file cannot establish which backend actually opened.
    if sys.platform == "darwin" and audio not in ("None", "SDL", "OpenAL"):
        raise ValueError(f"Unsupported macOS ares audio driver {audio!r}; use None, SDL or OpenAL")
    out=out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    settings = out / "settings.bml"
    saves = Path(save_dir).resolve() if save_dir is not None else out.resolve()
    saves.mkdir(parents=True, exist_ok=True)
    settings_text = SETTINGS.format(audio=audio, saves=saves, expansion_pak="true" if expansion_pak else "false")
    if save_memory:
        settings_text = settings_text.replace("AutoSaveMemory: false", "AutoSaveMemory: true")
    settings.write_text(settings_text + ("Video\n  Blocking: true\n" if video_sync else ""))
    cmd = [ARES, "--system", "Nintendo 64", "--settings-file", str(settings),
           "--no-file-prompt", *extra, str(rom)]
    start = time.monotonic()
    # A pseudo-terminal keeps ares's stdout line-buffered; a pipe holds the
    # last lines (including MR64 DONE) until ares exits.
    master, slave = pty.openpty()
    # Host GPU diagnostics can otherwise split a hex row mid-write. Keep the
    # emulator's serial stdout on the PTY and retain host stderr separately.
    with (out / "stderr.log").open("wb") as errors:
        proc = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=slave, stderr=errors)
    os.close(slave)
    log = (out / "log.txt").open("w")
    result = {"rom": str(rom), "command": cmd, "done": None, "frames": [], "begin": None,
              "video_sync": video_sync, "save_memory": save_memory, "save_dir": str(saves), "events": [],
              "stderr_log": "stderr.log"}
    header, rows = None, {}
    pending = b""
    done_at = None
    quit_requested = False

    def lines():
        nonlocal pending
        while time.monotonic() - start < timeout:
            if done_at is not None and time.monotonic() - done_at >= 31:
                result["memory_flush_wait_seconds"] = round(time.monotonic() - done_at, 3)
                return
            ready, _, _ = select.select([master], [], [], 0.5)
            if not ready:
                if proc.poll() is not None:
                    return
                continue
            try:
                chunk = os.read(master, 65536)
            except OSError:
                return
            if not chunk:
                return
            pending += chunk
            *complete, pending = pending.split(b"\n")
            for raw in complete:
                yield raw.decode("utf-8", "replace").rstrip("\r")

    try:
        for line in lines():
            if line.startswith("MR64FB "):
                parts = line.split(" ", 2)
                if parts[1] == "BEGIN":
                    if header is not None:
                        raise ValueError("framebuffer begins before previous frame ends")
                    header, rows = parts[2].split(), {}
                    if len(header) != 4:
                        raise ValueError("invalid framebuffer header")
                elif parts[1] == "END":
                    if header is None:
                        raise ValueError("framebuffer ends without a header")
                    png = out / f"frame-{header[0]}.png"
                    decode(header, rows, png)
                    result["frames"].append(png.name)
                    header = None
                else:
                    if header is None:
                        raise ValueError("framebuffer row without a header")
                    if parts[1] == "PART":
                        fields = parts[2].split()
                        if len(fields) != 3:
                            raise ValueError("invalid framebuffer fragment")
                        append_fragment(rows, *map(int, header[1:]), fields)
                        continue
                    y=int(parts[1])
                    if y in rows:
                        raise ValueError(f"duplicate framebuffer row {y}")
                    rows[y] = parts[2]
                continue
            log.write(line + "\n")
            if line.strip() == "******* CPU EXCEPTION *******":
                result["cpu_exception"] = line.strip()
                result["fatal"] = line.strip()
                result["done"] = None
                log.flush()
                continue
            if result.get("cpu_exception") and line.strip():
                result["cpu_exception"] = line.strip()
                result["fatal"] = "N64 CPU exception: " + line.strip()
                log.flush()
                break
            if line.startswith(("MR64 live fps=", "MR64 music room=", "MR64 profile progress=")):
                result["events"].append(dict(seconds=round(time.monotonic() - start, 6), line=line))
            if line.startswith("MR64 ") or "ASSERTION FAILED" in line:
                log.flush()
            if line.startswith("MR64 BEGIN"):
                result["begin"] = line
            if "ASSERTION FAILED" in line:
                result["fatal"] = line
                break
            if line.startswith("MR64 DONE"):
                result["done"] = line
                if not save_memory:
                    break
                # ares 148's documented source saves dirty memory on a
                # thirty-second host timer. Keep this owned process running
                # through a complete period before terminating it.
                done_at = time.monotonic()
                if quit_on_done and sys.platform == "darwin":
                    quit_requested = request_macos_quit(proc.pid)
        if header is not None:
            raise ValueError("unterminated framebuffer")
    except (ValueError,IndexError) as error:
        result["fatal"] = f"framebuffer capture failed: {error}"
        result["done"] = None
        result["capture_error"] = "capture-error.json"
        (out / "capture-error.json").write_text(json.dumps(
            dict(message=str(error),header=header,rows=rows),indent=2)+"\n")
        log.write(result["fatal"]+"\n")
    finally:
        if quit_requested and result["done"] and not result.get("fatal"):
            # PTY EOF can precede the wait status. A forced exit never counts.
            if proc.poll() is None and "memory_flush_wait_seconds" not in result:
                try:
                    proc.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    pass
            if proc.returncode == 0:
                result["memory_flush_on_quit"] = True
        proc.terminate()
        try:
            proc.wait(5)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
        os.close(master)
        log.close()
    # Record the configured request, not a claim that a physical audio device
    # opened. The AI-buffer capture and actual emulator output are distinct.
    configured_audio = None
    in_audio = False
    for line in settings.read_text().splitlines():
        if line and not line.startswith(" "):
            in_audio = line == "Audio"
        elif in_audio and line.startswith("  Driver: "):
            configured_audio = line.split(": ", 1)[1]
    result["audio_requested"] = audio
    result["audio_configured"] = configured_audio
    result["audio_configuration_matches"] = configured_audio == audio
    result["seconds"] = round(time.monotonic() - start, 2)
    (out / "result.json").write_text(json.dumps(result, indent=2) + "\n")
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("rom", type=Path)
    parser.add_argument("out", type=Path, help="new directory for the run")
    parser.add_argument("--timeout", type=float, default=60)
    parser.add_argument("--audio", default="None",
                        choices=("None", "SDL", "OpenAL") if sys.platform == "darwin" else None)
    parser.add_argument("--video-sync", action="store_true", help="pace emulation through video presentation")
    parser.add_argument("--save-memory", action="store_true", help="enable ares autosave and wait through its flush timer")
    parser.add_argument("--quit-on-done", action="store_true",
                        help="on macOS request a normal save-and-quit after DONE; otherwise use the autosave timer")
    parser.add_argument("--check-expansion-pak", action="store_true",
                        help="boot the interactive Temple ROM with 4 MiB and verify its Expansion Pak message")
    parser.add_argument("--save-dir", type=Path, help="private persistent emulator save directory")
    parser.add_argument("ares_args", nargs="*")
    args = parser.parse_args()
    if args.quit_on_done and not args.save_memory:
        parser.error("--quit-on-done requires --save-memory")
    if not shutil.which(ARES) and not Path(ARES).exists():
        print(f"ares not found: {ARES}", file=sys.stderr)
        return 1
    # All worktrees share the per-user test slot. A busy slot leaves no
    # queued launch behind. Closing the descriptor releases it after errors.
    lock_path = Path(tempfile.gettempdir()) / f"montezuma-n64-{os.getuid()}.lock"
    fd = os.open(lock_path, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "r+") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            parser.exit(1, "An N64 test is already running. No emulator was started.\n")
        def stop(signum, frame):
            raise SystemExit(128 + signum)
        signal.signal(signal.SIGTERM, stop)
        result = run(args.rom.resolve(), args.out, args.timeout, args.audio, args.ares_args, args.video_sync,
                     args.save_memory, args.save_dir, expansion_pak=not args.check_expansion_pak, quit_on_done=args.quit_on_done)
    print(json.dumps(result, indent=2))
    if args.check_expansion_pak:
        passed = (result.get("begin") == "MR64 BEGIN n4_play ram=4" and
                  result["done"] == "MR64 DONE Expansion Pak required frames=0")
    else:
        passed = result["done"] and " ok" in result["done"]
    return 0 if (passed and not result.get("fatal") and result["audio_configuration_matches"] and
                 (not args.save_memory or result.get("memory_flush_wait_seconds",0)>=31 or result.get("memory_flush_on_quit"))) else 1


if __name__ == "__main__":
    sys.exit(main())
