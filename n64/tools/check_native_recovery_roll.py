"""Compare Cat Caves native camera telemetry during coast and held-turn recovery."""
import argparse
import csv
import math
import subprocess
from pathlib import Path


def recovery(path, axes_probe):
    with path.open() as source:
        trace = list(csv.DictReader(source))
    rows = [row for row in trace if row["room"] == "LOWCAVEZ" and row["locomotion"] == "6"]
    ticks = [int(row["tick"]) for row in rows]
    times = [float(row["recovery_seconds"]) for row in rows]
    if (not rows or ticks != list(range(ticks[0], ticks[-1] + 1))
            or not 0 < times[0] < .02 or not 2.98 < times[-1] < 3
            or len(times) < 2 or not .023 < times[1] - times[0] < .025
            or any(not .015 < b - a < .017 for a, b in zip(times[1:], times[2:]))):
        raise ValueError(f"{path} lacks a continuous recovery at the fixture clock")
    roll = [float(row["camera_roll"]) for row in rows]
    expected = [math.pi / 16 * math.sin(math.pi * t) * math.sin(math.pi * t / 3)
                for t in times]
    errors = [abs(actual - target) for actual, target in zip(roll, expected)]
    if any(not error < .00003 for error in errors):
        raise ValueError(f"{path} diverges from the native recovery curve")
    if axes_probe:
        fields = ["yaw", "pitch", "recovery_seconds", "sim_dt"] + [
            f"view{i}{j}" for i in range(3) for j in range(3)]
        samples = "".join(" ".join(row[key] for key in fields) + "\n" for row in rows)
        before = next(row for row in trace if int(row["tick"]) == ticks[0] - 1)
        samples = f"{before['yaw']} {before['pitch']}\n" + samples
        subprocess.run([axes_probe.resolve()], input=samples, text=True, check=True)
    return ticks, roll, [float(row["yaw"]) for row in rows], max(errors)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("coast", type=Path)
    parser.add_argument("turn", type=Path)
    parser.add_argument("--axes-probe", type=Path)
    args = parser.parse_args()
    ticks, roll, heading, coast_error = recovery(args.coast, args.axes_probe)
    turn_ticks, turn_roll, turn_heading, turn_error = recovery(args.turn, args.axes_probe)
    if ticks != turn_ticks or roll != turn_roll:
        parser.error("coasting and turning produced different recovery traces")
    if (len(set(heading)) != 1 or heading[0] != turn_heading[0]
            or not any(abs(math.remainder(y - heading[0], math.tau)) > 3 for y in turn_heading)):
        parser.error("the recordings did not exercise the two required headings")
    print(f"{len(ticks)} matching samples per route, peak error "
          f"{max(coast_error, turn_error):.8f} radians")


if __name__ == "__main__":
    main()
