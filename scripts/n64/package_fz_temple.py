"""Bundle the private Temple FZ cartridge, its FZ touch skin and guide.

usage: package_fz_temple.py TEMPLE_FZ_DIR OUTPUT.zip

TEMPLE_FZ_DIR is the output of scripts/n64/fz_temple.sh (holds Temple-FZ.z64).
"""
import argparse
import hashlib
import io
import os
from pathlib import Path
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/n64/overlay"))
import harkinian_fz_skin  # noqa: E402

SKIN = "Harkinian Pad FZ Skin.zip"


def skin_bytes():
    with tempfile.TemporaryDirectory() as scratch:
        path = Path(scratch) / "skin.zip"
        harkinian_fz_skin.write(path)
        return path.read_bytes()


def package(temple_fz, output):
    files = {
        "Temple-FZ.z64": (temple_fz / "Temple-FZ.z64").read_bytes(),
        SKIN: skin_bytes(),
        "Play Guide - M64Plus FZ.txt": (ROOT / "n64/FZ_TEMPLE_PLAY_GUIDE.txt").read_bytes(),
        "Runtime and Font Notices.txt": (ROOT / "n64/REVIEW_NOTICES.txt").read_bytes(),
    }
    files["SHA256SUMS.txt"] = "".join(
        f"{hashlib.sha256(data).hexdigest()}  {name}\n" for name, data in sorted(files.items())).encode()
    with tempfile.TemporaryDirectory(dir=output.parent) as scratch:
        candidate = Path(scratch) / "temple-fz.zip"
        with zipfile.ZipFile(candidate, "x") as archive:
            for name, data in sorted(files.items()):
                entry = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
                entry.create_system = 3
                entry.external_attr = 0o100644 << 16
                entry.compress_type = zipfile.ZIP_DEFLATED
                archive.writestr(entry, data)
        with zipfile.ZipFile(candidate) as archive:
            if archive.namelist() != sorted(files) or any(archive.read(n) != d for n, d in files.items()):
                raise ValueError("Temple FZ ZIP differs from its input files")
        os.link(candidate, output)  # never overwrite an existing download


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("temple_fz", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    package(args.temple_fz, args.output)
    print(args.output)
