#!/usr/bin/env python3
"""Fingerprint the supplied retail disc and prepare a private extraction."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
DISC = ROOT / "ref/Montezuma's Return! (USA).iso"
DISC_SHA256 = "9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af"
EXE_SHA256 = "14a6b639f538d15b6920b66f92d981d96d0881b6b29b2831ba5927af6ba8f15b"
EXTRACTION = ROOT / "local/retail-us"


def digest(path):
    hasher = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1 << 20), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def verify_disc(path):
    value = digest(path)
    if value != DISC_SHA256:
        raise ValueError(f"{path}: unsupported disc SHA-256 {value}; expected {DISC_SHA256}")
    return value


def manifest(tree, disc_hash):
    files = {}
    for path in sorted(tree.rglob("*")):
        if path.is_symlink():
            raise ValueError(f"unexpected symbolic link in extracted disc: {path}")
        if path.is_file() and path.name != ".manifest.json":
            files[path.relative_to(tree).as_posix()] = {
                "bytes": path.stat().st_size, "sha256": digest(path)
            }
    if files.get("DATA/wmonte.exe", {}).get("sha256") != EXE_SHA256:
        raise ValueError("extraction does not contain the pinned software-renderer executable")
    return {"disc_sha256": disc_hash, "files": files}


def verify_imported_disc(tree):
    """Check the exact Files import before using it in a mobile game test."""
    stamp = tree / ".montezuma-disc"
    if stamp.is_symlink() or not stamp.is_file() or stamp.read_text(encoding="ascii") != DISC_SHA256 + "\n":
        raise ValueError("import the exact original disc through the iOS launcher first")
    actual = manifest(tree, DISC_SHA256)
    del actual["files"][stamp.name]
    if actual != json.loads((EXTRACTION / ".manifest.json").read_text()):
        raise ValueError("the imported disc tree differs from the audited retail extraction")
    return actual["files"]


def prepare(disc, tree):
    disc_hash = verify_disc(disc)
    stamp = tree / ".manifest.json"
    if stamp.is_file():
        actual = manifest(tree, disc_hash)
        if actual != json.loads(stamp.read_text()):
            raise ValueError(f"{tree}: extraction changed; move it aside before reimporting")
        return actual
    tree.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="montezuma-import-", dir=tree.parent) as tmp:
        candidate = Path(tmp) / "disc"
        subprocess.run(["7zz", "x", "-bd", "-y", f"-o{candidate}", str(disc.resolve())],
                       check=True, stdout=subprocess.DEVNULL)
        data = manifest(candidate, disc_hash)
        if tree.exists() and manifest(tree, disc_hash) != data:
            raise ValueError(f"{tree}: existing files differ from the disc; move them aside")
        if not tree.exists():
            candidate.rename(tree)
        temporary = Path(tmp) / "manifest"
        temporary.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")
        os.replace(temporary, stamp)
        return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--iso", type=Path, default=DISC)
    parser.add_argument("--extract", type=Path, metavar="DEST")
    args = parser.parse_args()
    try:
        data = prepare(args.iso, args.extract.resolve()) if args.extract else {
            "disc_sha256": verify_disc(args.iso), "bytes": args.iso.stat().st_size
        }
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"Input verification failed: {exc}\n")
    print(json.dumps(data, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
