#!/usr/bin/env python3
"""Launch a native build with the original ISO available as a read-only CD."""
import argparse
import os
from pathlib import Path
import plistlib
import subprocess
import tempfile

from inventory_inputs import DISC, ROOT, verify_disc


def plist(*command):
    return plistlib.loads(subprocess.check_output(command))


def mounted_image(iso):
    for image in plist("hdiutil", "info", "-plist").get("images", []):
        if Path(image.get("image-path", "")).resolve() == iso:
            for entity in image.get("system-entities", []):
                if "mount-point" in entity:
                    yield entity


def volume(entity):
    mount = Path(entity["mount-point"]).resolve()
    info = plist("diskutil", "info", "-plist", str(mount))
    if (info.get("FilesystemType") != "cd9660" or info.get("WritableVolume") is not False
            or info.get("WritableMedia") is not False or info.get("MountPoint") != str(mount)
            or info.get("DeviceNode") != entity.get("dev-entry") or not info.get("VolumeName")):
        raise ValueError(f"{mount}: expected a mounted read-only ISO9660 image")
    return str(mount), info["VolumeName"]


def launch(args):
    iso = args.iso.resolve()
    verify_disc(iso)
    binary = args.binary.resolve()
    if not os.access(binary, os.X_OK):
        raise ValueError(f"missing native executable: {binary}")
    attached = list(mounted_image(iso))
    owned = False
    with tempfile.TemporaryDirectory(prefix="montezuma-cd-") as tmp:
        try:
            if not attached:
                entities = plist("hdiutil", "attach", "-plist", "-readonly", "-nobrowse",
                                 "-mountpoint", str(Path(tmp).resolve()), str(iso))
                attached = [e for e in entities["system-entities"] if "mount-point" in e]
                owned = True
            if len(attached) != 1:
                raise ValueError(f"expected one mounted volume for {iso}, got {len(attached)}")
            mount, label = volume(attached[0])
            env = dict(os.environ, RECOMP_OPTICAL_MOUNT=mount, RECOMP_OPTICAL_LABEL=label)
            env.setdefault("RECOMP_EXE", str(ROOT / "local/play-us/wmonte.exe"))
            env.setdefault("RECOMP_DDRAW_MODES", "320x200x8,320x240x8,640x400x8,640x480x8,800x600x8")
            env.setdefault("RECOMP_PROFILE_DIR", str(ROOT / "local/native-profile"))
            env.setdefault("RECOMP_SHOW_WINDOW_ON_BOOT", "1")
            env.setdefault("RECOMP_SOFTWARE_FRAMEBUFFER", "1")
            extra = args.args[1:] if args.args[:1] == ["--"] else args.args
            return subprocess.call([str(binary), *extra], cwd=ROOT, env=env)
        finally:
            if owned:
                for entity in attached:
                    subprocess.run(["hdiutil", "detach", entity["dev-entry"]], check=False,
                                   stdout=subprocess.DEVNULL)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--iso", type=Path, default=DISC)
    parser.add_argument("--binary", type=Path, default=ROOT /
                        "build/native/MontezumaReturn.app/Contents/MacOS/MontezumaReturn")
    parser.add_argument("args", nargs=argparse.REMAINDER)
    try:
        code = launch(parser.parse_args())
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"Native launch failed: {exc}\n")
    return 128 - code if code < 0 else code


if __name__ == "__main__":
    raise SystemExit(main())
