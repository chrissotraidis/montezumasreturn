#!/usr/bin/env python3
"""Require non-silent N64 mixer output with no saturation or buffer starvation."""
import argparse
import json
from pathlib import Path
import re
import sys


def check(log):
    matches = re.findall(r"MR64 audio frames=(\d+) peak=(\d+) clipped=(\d+) rms=([\d.]+) pump_worst_us=(\d+) underruns=(\d+)", log.read_text())
    if len(matches) != 1:
        raise ValueError("expected one final audio counter report")
    values = matches[0]
    report = dict(frames=int(values[0]), peak=int(values[1]), clipped=int(values[2]),
                  rms=float(values[3]), pump_worst_us=int(values[4]), underruns=int(values[5]))
    cache=re.search(r"MR64 audio cached_buffers=(\d+) audited_samples=(\d+) mismatches=(\d+)",log.read_text())
    if cache:
        report['cache']=dict(zip(('buffers','audited_samples','mismatches'),map(int,cache.groups())))
    report["passed"] = report["frames"] > 0 and report["peak"] > 0 and report["clipped"] == 0 and report["underruns"] == 0
    if cache:
        report["passed"] &= report["cache"]["buffers"]>0 and report["cache"]["audited_samples"]>0 and report["cache"]["mismatches"]==0
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    args = parser.parse_args()
    result = check(args.log)
    print(json.dumps(result, indent=2))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
