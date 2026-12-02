"""Measure a completed perfect bonus route using its cartridge profile and gameplay trace."""
import argparse
import csv
import json
from pathlib import Path

from check_bonus_result import check as check_outcome
from check_profile import check as check_profile, profile_intervals


def measure(log, trace):
    result = check_outcome(log, trace, "perfect")
    profile = check_profile(log, "ok bonus result")
    with trace.open(newline="") as source:
        rows = csv.DictReader(source)
        tick = 0
        for tick, row in enumerate(rows, 1):
            if int(row["tick"]) != tick:
                raise ValueError("missing or reordered bonus input")
    inputs = tick - 1  # The trace includes the initial state.
    if profile["sections"]["player"]["count"] != inputs:
        raise ValueError("profile length differs from the gameplay trace")
    checks = profile["checks"]
    if not all(checks.get(key) for key in ("complete", "completed_frames", "memory_observer_scope")):
        raise ValueError("missing route completion, frame fence or memory observer")
    timing = profile["timing"]
    intervals = profile_intervals(log.read_text(), timing, inputs)
    if not intervals["valid"]:
        raise ValueError(intervals["reason"])
    return dict(inputs=inputs, result=result, frames=timing["frames"], fps=timing["fps"],
                memory=profile["memory"], intervals=intervals,
                meets_budget=(checks["memory"] and checks["frame_rate"] and intervals["below_30"] == 0
                              and (intervals["frame_counter"] == "presented" or inputs <= 1000)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    parser.add_argument("trace", type=Path)
    parser.add_argument("--require-budget", action="store_true",
                        help="fail when completed-frame or memory budgets are missed or unverified")
    args = parser.parse_args()
    report = measure(args.log, args.trace)
    print(json.dumps(report, indent=2))
    raise SystemExit(1 if args.require_budget and not report["meets_budget"] else 0)
