#!/usr/bin/env python3
"""Require positive, matching zone-contact counters in actual host/ROM logs."""
import argparse
import json
from pathlib import Path
import re


def read(path):
    rows = re.findall(r"MR64 zones samples=(\d+) health_loss=([\d.]+)", path.read_text())
    if len(rows) != 1:
        raise ValueError("expected one final zone-contact report")
    return dict(samples=int(rows[0][0]), health_loss=float(rows[0][1]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("host", type=Path)
    parser.add_argument("rom", type=Path)
    args = parser.parse_args()
    host, rom = read(args.host), read(args.rom)
    passed = host["samples"] == rom["samples"] and host["samples"] > 0 and host["health_loss"] > 0 \
        and abs(host["health_loss"]-rom["health_loss"]) <= 1e-6
    print(json.dumps(dict(passed=passed, host=host, rom=rom), indent=2))
    raise SystemExit(0 if passed else 1)
