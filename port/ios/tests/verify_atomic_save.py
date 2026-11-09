#!/usr/bin/env python3
"""Exercise the iOS save writer with a real interrupted simulator process."""
import argparse
from pathlib import Path
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parents[3]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("udid", help="UUID of a booted test simulator")
    args = parser.parse_args()
    output = ROOT / "build/mobile"
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="ios-save-test-", dir=output) as temp:
        root = Path(temp)
        binary = root / "atomic-save-check"
        subprocess.run(["xcrun", "--sdk", "iphonesimulator", "clang++", "-std=c++17",
                        "-target", "arm64-apple-ios17.0-simulator", "-Wall", "-Wextra", "-Werror",
                        "-I", str(ROOT / "port/ios"), str(ROOT / "port/ios/tests/atomic_save_check.cpp"),
                        "-o", str(binary)], check=True)
        subprocess.run(["codesign", "--force", "--sign", "-", str(binary)], check=True)
        target = root / "Y_______.plr"
        target.write_bytes(b"old save")
        command = ["xcrun", "simctl", "spawn", args.udid, str(binary), str(target)]

        subprocess.run(command + ["failed"], check=True, timeout=15)
        assert target.read_bytes() == b"old save" and not list(root.glob(".montezuma-guest-*"))
        interrupted = subprocess.run(command + ["interrupt"], capture_output=True, text=True, timeout=15)
        assert interrupted.returncode and "replacement staged and flushed" in interrupted.stdout, interrupted
        assert target.read_bytes() == b"old save"
        abandoned, = root.glob(".montezuma-guest-*")
        assert abandoned.read_bytes() == b"replacement"

        unrelated = root / ".montezuma-guest-not-a-staged-save"
        unrelated.write_bytes(b"unrelated")
        subprocess.run(command + ["recover"], check=True, timeout=15)
        assert not abandoned.exists() and unrelated.read_bytes() == b"unrelated"
        assert target.read_bytes() == b"old save"
        subprocess.run(command + ["commit"], check=True, timeout=15)
        assert target.read_bytes() == b"replacement"
        subprocess.run(command + ["update"], check=True, timeout=15)
        assert target.read_bytes() == b"reZlacement"
        print("A failed write and a killed iOS process kept the old save; restart cleared the orphan.")
        print("Successful replacements and in-place updates persisted.")


if __name__ == "__main__":
    main()
