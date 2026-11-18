#!/usr/bin/env python3
"""Compare retained attachment matrices from actual host and ROM replays."""
import argparse
import json
import math
from pathlib import Path


def read(path):
    result = {}
    for line in path.read_text().splitlines():
        if not line.startswith("MR64POSE "):
            continue
        fields = line.split()[1:]
        if len(fields) != 14:
            raise ValueError("invalid attachment pose row")
        key = tuple(map(int, fields[:2]))
        if key in result:
            raise ValueError("duplicate attachment pose row")
        values = list(map(float, fields[2:]))
        if not all(map(math.isfinite, values)):
            raise ValueError("non-finite attachment pose")
        result[key] = values
    if not result:
        raise ValueError("no attachment pose rows")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("host", type=Path)
    parser.add_argument("rom", type=Path)
    parser.add_argument("--tolerance", type=float, default=1e-4)
    args = parser.parse_args()
    host, rom = read(args.host), read(args.rom)
    keys = host.keys() & rom.keys()
    error = max((abs(a-b) for key in keys for a, b in zip(host[key], rom[key])), default=float("inf"))
    result = dict(passed=host.keys() == rom.keys() and error <= args.tolerance,
                  host_rows=len(host), rom_rows=len(rom), max_component_error=error,
                  tolerance=args.tolerance)
    print(json.dumps(result, indent=2))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
