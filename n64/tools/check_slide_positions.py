"""Check how a continuous native Temple sweep trace advances Max's position."""

import argparse
import csv
import math
import struct
from collections import Counter
from pathlib import Path


def float32(value):
    return struct.unpack("=f", struct.pack("=f", float(value)))[0]


def check_contact_points(rows, path):
    counts = Counter()
    largest_error = 0.0
    with path.open() as source:
        for plane in csv.DictReader(source):
            index = int(plane["sweep"])
            if not 0 <= index < len(rows):
                raise ValueError(f"{path}: invalid sweep {index}")
            row = rows[index]
            if (plane["tick"] != row["tick"] or plane["physics"] != row["physics"]
                    or int(plane["contact"]) != counts[index]):
                raise ValueError(f"{path}: unmatched contact at sweep {index}")
            delta = [float32(row[k]) - float32(plane["p" + k]) for k in "xyz"]
            distance = math.hypot(*delta)
            if not 0 < distance < 0.5:
                raise ValueError(f"{path}: point outside the player sphere at sweep {index}")
            for component, axis in zip(delta, "xyz"):
                observed = float32(plane["n" + axis])
                error = abs(component / distance - observed)
                if not error <= 5e-8:
                    raise ValueError(f"{path}: contact direction disagrees at sweep {index}")
                largest_error = max(largest_error, error)
            counts[index] += 1
    if any(counts[i] != int(row["contacts"]) for i, row in enumerate(rows)):
        raise ValueError(f"{path}: missing or extra contacts")
    print(f"{path}: {sum(counts.values())} point directions matched, "
          f"maximum component error {largest_error:.3g}")


def check_capture(path, check_planes):
    with path.open() as source:
        rows = list(csv.DictReader(source))
    if check_planes:
        check_contact_points(rows, path.with_name("planes.csv"))
    ticks = Counter(int(row["tick"]) for row in rows)
    if (len(ticks) < 2 or sorted(ticks) != list(range(min(ticks), max(ticks) + 1))
            or set(ticks.values()) != {10} or len({r["physics"] for r in rows}) != 1):
        raise ValueError(f"{path}: expected consecutive complete ten-sweep player ticks")

    by_contact = Counter()
    requested_misses = 0
    for index, (row, following) in enumerate(zip(rows, rows[1:])):
        if int(following["tick"]) - int(row["tick"]) not in (0, 1):
            raise ValueError(f"{path}: unordered sweeps at row {index}")
        by_contact[int(row["contacts"])] += 1
        step = float32(row["h"])
        requested_matches = True
        for axis in "xyz":
            start = float32(row[axis])
            observed = float32(following[axis])
            reached = float32(row["reached_v" + axis])
            requested = float32(row["target_v" + axis])
            if float32(start + float32(step * reached)) != observed:
                raise ValueError(f"{path}: sweep {index} disagrees on {axis}")
            requested_matches &= float32(start + float32(step * requested)) == observed
        requested_misses += int(not requested_matches)
    if not all(by_contact[count] for count in (0, 1, 2)):
        raise ValueError(f"{path}: expected free flight, one face and two faces")
    print(f"{path.name}: {len(rows)-1} position advances matched, "
          f"{requested_misses} differed using requested velocity; "
          f"contact counts {dict(sorted(by_contact.items()))}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("captures", type=Path, nargs="+")
    parser.add_argument("--check-planes", action="store_true",
                        help="also verify contact points in the adjacent planes.csv")
    args = parser.parse_args()
    for capture in args.captures:
        check_capture(capture, args.check_planes)
