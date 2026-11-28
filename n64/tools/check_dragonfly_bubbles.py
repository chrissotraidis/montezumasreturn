#!/usr/bin/env python3
"""Measure the native WRITE bubble population while collecting the second disc."""
import argparse
import csv
import json
from collections import Counter
from pathlib import Path


def measure(directory):
    with (directory / "campaign.csv").open(newline="") as source:
        ticks = {int(row["tick"]): float(row["sim_dt"]) for row in csv.DictReader(source)}
    periods = {}
    last_seen = {}
    active_seconds = []
    launches = []
    population = Counter()
    with (directory / "entities.csv").open(newline="") as source:
        for row in csv.DictReader(source):
            if row["id"] in ("BUBFACT", "FZONE") and row["factory_period"]:
                periods[row["object"]] = float(row["factory_period"])
            if row["id"] != "BOBBLES":
                continue
            tick, address = int(row["tick"]), row["object"]
            previous, index = last_seen.get(address, (-2, -1))
            if previous != tick - 1:
                index = len(active_seconds)
                active_seconds.append(0.)
                launches.append(tuple(float(row[k]) for k in ("vx", "vy", "vz")))
            last_seen[address] = (tick, index)
            population[tick] += 1
            if row["active"] == "1":
                active_seconds[index] += ticks[tick]
    periods = sorted(periods.values())
    full_runs = sum(14.9 <= seconds <= 15.1 for seconds in active_seconds)
    peak = max(population.values(), default=0)
    return dict(factory_periods=periods, observed_births=len(launches), peak_live=peak,
                launches_at_authored_velocity=launches.count((0., 2., 0.)),
                active_lifetimes_near_fifteen_seconds=full_runs,
                passed=(periods == [4, 5, 6, 8, 9] and len(launches) >= 20 and
                        peak >= 16 and full_runs >= 20 and all(v == (0., 2., 0.) for v in launches)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    result = measure(parser.parse_args().directory)
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["passed"] else 1)
