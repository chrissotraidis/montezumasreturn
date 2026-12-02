"""Copy the two private playtest ROMs and their profiles to a selected Android device."""
import argparse
import hashlib
from pathlib import Path, PurePosixPath
import shlex
import subprocess
import tempfile
import zipfile


def install(archive_path, serial, config_dir, rom_dir, adb):
    folders = [PurePosixPath(rom_dir), PurePosixPath(config_dir) / "ParaLLEl N64"]
    if any(not p.is_absolute() or ".." in p.parts for p in folders):
        raise ValueError("Use absolute Android directory paths")

    def shell(*args):
        return subprocess.check_output(
            [adb, "-s", serial, "shell", shlex.join(map(str, args))], text=True
        ).strip()

    # Verify all local inputs and check all four destinations before copying.
    with zipfile.ZipFile(archive_path) as archive, tempfile.TemporaryDirectory() as scratch:
        checks = {}
        for line in archive.read("SHA256SUMS.txt").decode().splitlines():
            digest, name = line.split("  ", 1)
            checks[name] = digest
        files = []
        for stem in ("Temple-Demo-ParaLLEl", "Full-Campaign-ParaLLEl"):
            for suffix, folder in zip((".n64", ".opt"), folders):
                name = stem + suffix
                data = archive.read(name)
                digest = hashlib.sha256(data).hexdigest()
                if digest != checks.get(name):
                    raise ValueError(f"Bad package checksum for {name}")
                local = Path(scratch) / name
                local.write_bytes(data)
                files.append((local, folder / name, digest))
        shell("mkdir", "-p", *folders)
        pending = []
        for local, destination, digest in files:
            exists = subprocess.run([adb, "-s", serial, "shell",
                                     shlex.join(["test", "-e", str(destination)])])
            if exists.returncode == 1:
                pending.append((local, destination, digest))
            else:
                exists.check_returncode()
                if shell("sha256sum", destination).split()[0] != digest:
                    raise ValueError(f"An existing file has different contents: {destination}")

        for local, destination, digest in pending:
            temp = shell("mktemp", destination.parent / ".mr64-XXXXXXXX")
            try:
                subprocess.run([adb, "-s", serial, "push", str(local), temp], check=True)
                if shell("sha256sum", temp).split()[0] != digest:
                    raise ValueError(f"Transfer checksum failed for {local.name}")
                shell("mv", "-n", temp, destination)
                if shell("sha256sum", destination).split()[0] != digest:
                    raise ValueError(f"Destination changed during transfer: {destination}")
            finally:
                shell("rm", "-f", temp)
    print(f"Verified both ROMs in {folders[0]} and both profiles in {folders[1]}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--serial", required=True, help="device serial shown by adb devices")
    parser.add_argument("--config-dir", required=True, help="RetroArch Settings > Directory > Config")
    parser.add_argument("--rom-dir", default="/sdcard/Download/Montezuma")
    parser.add_argument("--adb", default="adb", help="path to Android platform-tools adb")
    args = parser.parse_args()
    try:
        install(args.archive, args.serial, args.config_dir, args.rom_dir, args.adb)
    except (OSError, ValueError, KeyError, zipfile.BadZipFile, subprocess.CalledProcessError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")
