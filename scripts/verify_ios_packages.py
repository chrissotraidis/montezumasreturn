#!/usr/bin/env python3
"""Check both private iOS app packages against the pinned retail disc manifest."""

import argparse
import json
from pathlib import Path
import plistlib
import re
import subprocess

from inventory_inputs import DISC_SHA256, ROOT, digest
from ios_crash_symbols import APP, BUNDLE, uuid_for, xcode


TOOLKIT = ROOT / "local/tools/recomp-toolkit/third_party"
SUPPORT_FILES = {
    "ffmpeg-NOTICE.md": TOOLKIT / "ffmpeg/NOTICE.md",
    "general-midi-LICENSE.txt": TOOLKIT / "soundfonts/generaluser-gs/LICENSE",
    "general-midi.sf2": TOOLKIT / "soundfonts/generaluser-gs/GeneralUser-GS.sf2",
}


def inspect(app, platform, originals, symbol_sha256):
    with (app / "Info.plist").open("rb") as file:
        info = plistlib.load(file)
    apple_platform = {"IOSSIMULATOR": "iPhoneSimulator", "IOS": "iPhoneOS"}[platform]
    if (info.get("CFBundleIdentifier"), info.get("CFBundleExecutable"),
            info.get("CFBundleSupportedPlatforms"), info.get("MinimumOSVersion")) != (
                BUNDLE, APP, [apple_platform], "17.0"):
        raise ValueError(f"unexpected bundle metadata for {platform}: {app}")
    if (info.get("UIDeviceFamily") != [1, 2] or info.get("UIFileSharingEnabled") is not True
            or info.get("LSSupportsOpeningDocumentsInPlace") is not True):
        raise ValueError(f"expected an iPhone/iPad app with Files support: {app}")
    landscape = {"UIInterfaceOrientationLandscapeLeft", "UIInterfaceOrientationLandscapeRight"}
    if (set(info.get("UISupportedInterfaceOrientations", ())) !=
            landscape | {"UIInterfaceOrientationPortrait"} or
            set(info.get("UISupportedInterfaceOrientations~ipad", ())) != landscape):
        raise ValueError(f"unexpected iPhone or iPad orientation policy in {app}")
    executable = app / APP
    if xcode("lipo", "-archs", executable).split() != ["arm64"]:
        raise ValueError(f"expected only ARM64 in {executable}")
    load_command = xcode("vtool", "-show-build", executable)
    for key, expected in (("platform", platform), ("minos", "17.0")):
        if re.findall(rf"(?m)^\s*{key}\s+(\S+)\s*$", load_command) != [expected]:
            raise ValueError(f"expected {key} {expected} in {executable}")
    sdk = re.findall(r"(?m)^\s*sdk\s+(\S+)\s*$", load_command)
    if len(sdk) != 1:
        raise ValueError(f"expected one SDK version in {executable}")
    libraries = xcode("otool", "-L", executable)
    if "XCTest" in libraries:
        raise ValueError(f"production binary links XCTest: {executable}")
    for framework in ("UIKit", "Metal", "CoreAudio"):
        if f"/System/Library/Frameworks/{framework}.framework/{framework} " not in libraries:
            raise ValueError(f"missing {framework} framework in {executable}")

    prohibited = {".iso", ".wpr", ".smk", ".exe"}
    files = 0
    for path in app.rglob("*"):
        if path.is_symlink():
            raise ValueError(f"unexpected symbolic link in package: {path}")
        if not path.is_file():
            continue
        files += 1
        if path.suffix.lower() in prohibited or digest(path) in originals:
            raise ValueError(f"retail disc payload in package: {path}")

    layouts = sorted((ROOT / "port/layouts").glob("*.json"))
    for source in layouts:
        packaged = app / "controls" / source.name
        if packaged.read_bytes() != source.read_bytes():
            raise ValueError(f"packaged controls do not match source: {packaged}")
    mapper = ROOT / "port/layouts/mapper-v1.txt"
    if (app / "controls" / mapper.name).read_bytes() != mapper.read_bytes():
        raise ValueError(f"missing or stale controller profile in {app}")
    art = ROOT / "port/ios/art/temple-entrance.jpg"
    if (app / art.name).read_bytes() != art.read_bytes():
        raise ValueError(f"packaged launcher artwork does not match source: {app / art.name}")
    for name, source in SUPPORT_FILES.items():
        if digest(app / name) != digest(source):
            raise ValueError(f"packaged support file does not match the toolkit: {app / name}")
    symbols = app / "symbols.json"
    if not symbols.is_file() or digest(symbols) != symbol_sha256:
        raise ValueError(f"missing or stale generated guest symbol map: {symbols}")
    if platform == "IOSSIMULATOR":
        subprocess.run(["codesign", "--verify", "--strict", str(app)], check=True)
    return {"platform": platform, "architecture": "arm64", "minimum_os": "17.0",
            "sdk": sdk[0],
            "uuid": uuid_for(executable), "executable_sha256": digest(executable),
            "files_checked_for_retail_payload": files, "matched_control_layouts": len(layouts),
            "matched_controller_profile": mapper.name, "matched_launcher_artwork": art.name, "matched_support_files": sorted(SUPPORT_FILES),
            "guest_symbol_sha256": symbol_sha256}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("simulator", type=Path, help="ARM64 Simulator .app")
    parser.add_argument("device", type=Path, help="ARM64 iOS device .app (signing not required)")
    parser.add_argument("--disc-manifest", type=Path, default=ROOT / "build/native/disc-manifest.json")
    parser.add_argument("--symbol-map", type=Path,
                        default=ROOT / "build/native/recomp/gen/symbols.json")
    args = parser.parse_args()
    try:
        manifest = json.loads(args.disc_manifest.read_text())
        if manifest["disc_sha256"] != DISC_SHA256 or len(manifest["files"]) != 154:
            raise ValueError("expected the pinned V1.29W manifest with all 154 files")
        symbols = json.loads(args.symbol_map.read_text())
        if (symbols["exe_sha256"] != manifest["files"]["DATA/wmonte.exe"]["sha256"] or
                not symbols["functions"]):
            raise ValueError("expected a generated symbol map for the audited retail executable")
        symbol_sha256 = digest(args.symbol_map)
        originals = {DISC_SHA256, *(entry["sha256"] for entry in manifest["files"].values())}
        report = [inspect(args.simulator, "IOSSIMULATOR", originals, symbol_sha256),
                  inspect(args.device, "IOS", originals, symbol_sha256)]
        print(json.dumps({"disc_sha256": DISC_SHA256, "packages": report}, indent=2))
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
        parser.exit(1, f"iOS package check: {error}\n")


if __name__ == "__main__":
    main()
