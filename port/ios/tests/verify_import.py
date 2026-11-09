#!/usr/bin/env python3
"""Run the iOS disc/profile import code against the audited inputs on macOS."""
import hashlib
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import zipfile


ROOT = Path(__file__).resolve().parents[3]
IOS = ROOT / "port/ios"
KIT = ROOT / "local/tools/recomp-toolkit"
sys.path.insert(0, str(ROOT / "scripts"))
from inventory_inputs import DISC, EXTRACTION, manifest, verify_disc  # noqa: E402
from generate_ios_disc_manifest import generate  # noqa: E402


def run(*args):
    subprocess.run(list(map(str, args)), check=True)


def reject(*args):
    assert subprocess.run(list(map(str, args)), check=False).returncode == 1


def build(output):
    sdk = subprocess.check_output(["xcrun", "--sdk", "macosx", "--show-sdk-path"], text=True).strip()
    generate(EXTRACTION / ".manifest.json", output / "monte_disc_manifest.inc")
    miniz = output / "miniz.o"
    run("xcrun", "--sdk", "macosx", "clang", "-isysroot", sdk, "-DMINIZ_NO_ZLIB_COMPATIBLE_NAMES",
        "-c", KIT / "third_party/miniz/miniz.c", "-o", miniz)
    binary = output / "import-check"
    run("xcrun", "--sdk", "macosx", "clang++", "-isysroot", sdk, "-std=c++17", "-Wall", "-Wextra",
        "-Werror", f"-I{IOS}", f"-I{KIT}", f"-I{output}", IOS / "disc.cpp", IOS / "profile.cpp", miniz,
        IOS / "tests/import_check.cpp", "-o", binary)
    return binary


def verify_import(binary, output):
    sha = verify_disc(DISC)
    expected = manifest(EXTRACTION, sha)["files"]
    disc = output / "Disc"
    run(binary, "disc", DISC, disc)
    stamp = disc / ".montezuma-disc"
    assert stamp.read_text() == sha + "\n"
    actual = manifest(disc, sha)["files"]
    del actual[stamp.name]
    assert actual == expected
    assert (disc / "DATA/wmonte.exe").stat().st_mode & stat.S_IWUSR == 0

    initial_inode = disc.stat().st_ino
    run(binary, "cancel", DISC, disc)
    assert disc.stat().st_ino == initial_inode and not list(output.glob(".montezuma-disc-*"))
    with (output / "other.iso").open("wb") as other:
        other.truncate(DISC.stat().st_size)  # wrong image of the correct size
    reject(binary, "disc", output / "other.iso", disc)
    assert disc.stat().st_ino == initial_inode and stamp.read_text() == sha + "\n"

    archive = disc / "DATA/flingy.wpr"
    saved_archive = output / archive.name
    archive.rename(saved_archive)
    run(binary, "inspect", disc, "DATA/flingy.wpr")
    archive.symlink_to(saved_archive)
    run(binary, "inspect", disc, "DATA/flingy.wpr")
    archive.unlink()
    archive.write_bytes(saved_archive.read_bytes())
    with archive.open("r+b") as damaged:
        original = damaged.read(1)
        damaged.seek(0)
        damaged.write(bytes([original[0] ^ 1]))
    assert archive.stat().st_size == saved_archive.stat().st_size
    run(binary, "inspect", disc, "DATA/flingy.wpr")

    run(binary, "disc", DISC, disc)
    assert disc.stat().st_ino != initial_inode and not list(output.glob(".montezuma-disc-*"))
    assert archive.read_bytes() == saved_archive.read_bytes()
    run(binary, "inspect", disc, "ready")
    print(f"{len(expected)} original disc files match; cancellation/rejection kept the prior disc.")
    print("Missing, linked, and same-size damaged level archives were rejected; reimport repaired the disc.")


def verify_saves(binary, output):
    before, after = output / "profile-before", output / "profile-after"
    before.mkdir()
    after.mkdir()
    player, other = bytes([9]) + bytes(0x981), bytes(0x982)
    (before / "player.lst").write_bytes(b"MAX*\r\n")
    (before / "MAX_____.plr").write_bytes(player)
    (before / "session.lock").touch()
    (after / "player.lst").write_bytes(b"Y*\r\n")
    (after / "Y_______.plr").write_bytes(other)
    archive = output / "saves.zip"
    run(binary, "export-saves", before, archive)
    with zipfile.ZipFile(archive) as zipped:
        assert set(zipped.namelist()) == {"player.lst", "max_____.plr"}
    run(binary, "import-saves", archive, after)
    assert (after / "player.lst").read_bytes() == b"MAX*\r\nY\r\n"
    assert (after / "max_____.plr").read_bytes() == player
    assert (after / "Y_______.plr").read_bytes() == other
    snapshot = {p.name: hashlib.sha256(p.read_bytes()).digest() for p in after.iterdir()}
    for bad in ("../evil.plr", "MAX_____.PLR", "configs/settings.txt"):
        with zipfile.ZipFile(archive, "w") as zipped:
            zipped.writestr("player.lst", b"MAX*\r\n")
            zipped.writestr("max_____.plr", player)
            zipped.writestr(bad, player)
        reject(binary, "import-saves", archive, after)
        assert {p.name: hashlib.sha256(p.read_bytes()).digest() for p in after.iterdir()} == snapshot
    print("Save ZIP round trip preserved the retail bytes and the other player; unsafe ZIPs were rejected.")


if __name__ == "__main__":
    target = ROOT / "build/mobile"
    target.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="verify-import-", dir=target) as temp:
        directory = Path(temp)
        helper = build(directory)
        verify_import(helper, directory)
        verify_saves(helper, directory)
