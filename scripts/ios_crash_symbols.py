#!/usr/bin/env python3
"""Keep exact mobile build symbols and resolve app frames in an Apple .ips report."""

import argparse
import json
from pathlib import Path
import plistlib
import re
import subprocess
import tempfile

from inventory_inputs import ROOT, digest


APP = "MontezumaReturn"
BUNDLE = "local.montezumas-return.native"
SYMBOLS = ROOT / "build/mobile/symbols"
UUID = r"[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}"


def xcode(*args):
    return subprocess.check_output(["xcrun", *map(str, args)], text=True)


def uuid_for(binary):
    uuids = re.findall(rf"(?m)^UUID: ({UUID}) \(arm64\) ", xcode("dwarfdump", "--uuid", binary))
    if len(uuids) != 1:
        raise ValueError(f"expected one ARM64 UUID in {binary}")
    return uuids[0].lower()


def dwarf(folder):
    return folder / (APP + ".app.dSYM") / "Contents/Resources/DWARF" / APP


def check_archive(folder, expected):
    info = json.loads((folder / "build.json").read_text())
    if info["uuid"] != expected or uuid_for(dwarf(folder)) != expected:
        raise ValueError(f"archived symbols do not match build {expected}")
    return info


def archive(app):
    with (app / "Info.plist").open("rb") as stream:
        info = plistlib.load(stream)
    if (info.get("CFBundleIdentifier"), info.get("CFBundleExecutable")) != (BUNDLE, APP):
        raise ValueError("expected a Montezuma's Return iOS app bundle")
    binary = app / APP
    build = xcode("vtool", "-show-build", binary)
    platform = re.search(r"(?m)^\s*platform (IOS|IOSSIMULATOR)\s*$", build)
    if not platform:
        raise ValueError("expected an iOS or iOS Simulator executable")
    sdk = re.search(r"(?m)^\s*sdk (\S+)\s*$", build)
    uuid = uuid_for(binary)
    destination = SYMBOLS / uuid
    if destination.is_dir():
        check_archive(destination, uuid)
        return destination
    SYMBOLS.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".archive-", dir=SYMBOLS) as tmp:
        pending = Path(tmp) / uuid
        pending.mkdir()
        subprocess.run(["xcrun", "dsymutil", str(binary), "-o", str(pending / (APP + ".app.dSYM"))], check=True)
        metadata = {"uuid": uuid, "architecture": "arm64", "platform": platform[1],
                    "sdk": sdk[1] if sdk else None, "executable_sha256": digest(binary)}
        (pending / "build.json").write_text(json.dumps(metadata, indent=2) + "\n")
        check_archive(pending, uuid)
        pending.rename(destination)
    return destination


def read_crash(path):
    with path.open() as stream:
        header = json.loads(stream.readline())
        payload = json.load(stream)
    if (str(header.get("bug_type")) != "309" or payload.get("procName") != APP
            or payload.get("bundleInfo", {}).get("CFBundleIdentifier") != BUNDLE
            or header.get("bundleID", BUNDLE) != BUNDLE):
        raise ValueError("expected a Montezuma's Return Apple crash report (.ips)")
    return header, payload


def symbolicate(path):
    header, crash = read_crash(path)
    candidates = [(i, image) for i, image in enumerate(crash["usedImages"])
                  if image.get("name") == APP and image.get("arch") == "arm64"]
    if len(candidates) != 1:
        raise ValueError("expected one ARM64 MontezumaReturn image in the report")
    index, image = candidates[0]
    uuid = image.get("uuid", "").lower()
    if not re.fullmatch(UUID, uuid) or header.get("slice_uuid", uuid).lower() != uuid:
        raise ValueError("crash report has an invalid or inconsistent build UUID")
    folder = SYMBOLS / uuid
    if not folder.is_dir():
        raise ValueError(f"no archived dSYM for build {uuid}; archive the matching app build")
    build = check_archive(folder, uuid)
    base, size = image["base"], image["size"]
    groups = []
    for n, thread in enumerate(crash["threads"]):
        offsets = [frame["imageOffset"] for frame in thread.get("frames", []) if frame.get("imageIndex") == index]
        if offsets:
            groups.append((n, offsets))
    unique = sorted({offset for _, offsets in groups for offset in offsets})
    if not unique or any(not 0 <= offset < size for offset in unique):
        raise ValueError("crash report has missing or invalid app frame addresses")
    # Keep command lines bounded for crash reports with many threads.
    names = {}
    for start in range(0, len(unique), 256):
        offsets = unique[start:start + 256]
        lines = xcode("atos", "-arch", "arm64", "-o", dwarf(folder), "-l", hex(base),
                      *(hex(base + offset) for offset in offsets)).splitlines()
        if len(lines) != len(offsets):
            raise ValueError("unexpected output from atos")
        names.update(zip(offsets, lines))
    if all(re.fullmatch(r"0x[\da-fA-F]+", name.strip()) for name in names.values()):
        raise ValueError("the matching dSYM did not resolve any app frames")
    fault = crash.get("faultingThread")
    return {"build_uuid": uuid, "platform": build["platform"], "architecture": "arm64",
            "exception": {k: crash.get("exception", {}).get(k) for k in ("type", "signal")},
            "faulting_thread": fault, "threads": [
                {"index": n, "faulting": n == fault,
                 "app_frames": [{"image_offset": hex(off), "symbol": names[off]} for off in offsets]}
                for n, offsets in groups]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    save = commands.add_parser("archive", help="archive a built .app's exact debug symbols")
    save.add_argument("app", type=Path)
    report = commands.add_parser("report", help="resolve the app frames from a matching .ips crash")
    report.add_argument("ips", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "archive":
            print(archive(args.app.resolve()))
        else:
            print(json.dumps(symbolicate(args.ips), indent=2))
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as error:
        parser.exit(1, f"iOS crash symbols: {error}\n")


if __name__ == "__main__":
    main()
