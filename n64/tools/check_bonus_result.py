#!/usr/bin/env python3
"""Require the actual timed-stage outcome, remaining hats, score and final state."""
import argparse
import csv
import json
from pathlib import Path
import re


def check(log, trace, expected):
    pattern = (r"^MR64 bonus perfect=(\d+) expired=(\d+) remaining=([\d.]+) hats=(\d+) "
               r"deaths=(\d+) treasure=(\d+)/(\d+) points=(\d+)$")
    matches = re.findall(pattern, log.read_text(), re.MULTILINE)
    if len(matches) != 1:
        raise ValueError("expected one cartridge bonus result")
    perfect, expired, remaining, hats, deaths, taken, total, score = matches[0]
    with trace.open(newline="") as source:
        last = None
        for last in csv.DictReader(source):
            pass
    if not last or last["state"] != "6" or last["score"] != score or last["lives"] != hats:
        raise ValueError("bonus result disagrees with terminal gameplay state")
    outcomes = dict(perfect=perfect == "1" and taken == total and int(total) > 0 and int(hats) > 0,
                    timeout=expired == "1" and float(remaining) == 0 and hats == "1" and deaths == "0",
                    death=hats == "0" and deaths == "1" and float(remaining) > 0)
    if not outcomes[expected] or sum(outcomes.values()) != 1:
        raise ValueError(f"unexpected bonus result {matches[0]}")
    return dict(outcome=expected, remaining=float(remaining), hats=int(hats), deaths=int(deaths),
                score=int(score), treasure=[int(taken), int(total)], passed=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    parser.add_argument("trace", type=Path)
    parser.add_argument("outcome", choices=("perfect", "timeout", "death"))
    parser.add_argument("--collection", type=int, nargs=3, metavar=("TAKEN","TOTAL","POINTS"))
    args = parser.parse_args()
    report = check(args.log, args.trace, args.outcome)
    if args.collection and args.collection != [*report["treasure"], report["score"]]:
        raise ValueError("cartridge collection or score differs from the expected route")
    print(json.dumps(report, indent=2))
