"""Decode short ISViewer framebuffer messages from a private Android core log."""
import argparse
from pathlib import Path

from run_ares import append_fragment, decode


def extract(log, output):
    output.mkdir()
    header = None
    rows = {}
    count = 0
    with log.open() as stream:
        for line in stream:
            _, marker, message = line.partition("MR64FB ")
            if not marker:
                continue
            fields = message.split()
            if fields[:1] == ["BEGIN"] and len(fields) == 5 and header is None:
                header = fields[1:]
                frame, width, height, bpp = map(int, header)
                if frame < 0 or width <= 0 or height <= 0 or bpp not in (2, 4):
                    raise ValueError("invalid frame header")
                rows = {}
            elif fields[:1] == ["PART"] and len(fields) == 4 and header is not None:
                append_fragment(rows, width, height, bpp, fields[1:])
            elif fields[:1] == ["END"] and header is not None and fields[1:] == [header[0]]:
                target = output / f"frame-{frame}.png"
                if target.exists():
                    raise ValueError("duplicate framebuffer")
                decode(header, rows, target)
                header = None
                count += 1
            else:
                raise ValueError("unexpected framebuffer message")
    if header is not None or not count:
        raise ValueError("incomplete framebuffer capture")
    return count


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    parser.add_argument("output", type=Path, help="new private capture directory")
    args = parser.parse_args()
    print(f"Decoded {extract(args.log, args.output)} complete frames")
