"""Check that the Mac app and its bundled media libraries can load at the advertised OS floor."""

from pathlib import Path
import argparse
import plistlib
import subprocess


def version(text):
    parts = [int(part) for part in text.split(".")]
    return tuple(parts + [0] * (3 - len(parts)))


def verify(app):
    contents = app / "Contents"
    with (contents / "Info.plist").open("rb") as stream:
        info = plistlib.load(stream)
    minimum = info["LSMinimumSystemVersion"]
    executable = contents / "MacOS" / info["CFBundleExecutable"]
    for binary in [executable, *sorted((contents / "Frameworks").glob("*.dylib"))]:
        output = subprocess.check_output(
            ["xcrun", "vtool", "-arch", "arm64", "-show-build", binary], text=True
        )
        fields = dict(line.split() for line in output.splitlines() if len(line.split()) == 2)
        if fields.get("platform") != "MACOS" or "minos" not in fields:
            raise ValueError(f"{binary.name} has no arm64 macOS build version")
        if version(fields["minos"]) > version(minimum):
            raise ValueError(f"{binary.name} requires macOS {fields['minos']}, bundle declares {minimum}")
        print(f"{binary.name}: arm64, minimum macOS {fields['minos']}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("app", type=Path)
    args = parser.parse_args()
    try:
        verify(args.app)
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Mac bundle check failed: {error}\n")
