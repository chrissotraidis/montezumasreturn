"""Compare the title-loaded Cat Caves recovery against uninterrupted host input."""
import argparse
import csv
import json
import math
from pathlib import Path
import re


def check(trace, log, generation, view_trace=None):
    with trace.open() as source:
        rows = {int(row["tick"]): row for row in csv.DictReader(source)}
    text = log.read_text()
    restored = re.findall(r"^MR64 title restored rom:/rec/ generation=(\d+) stage=(\S+)$", text, re.M)
    if restored != [(str(generation), rows[generation]["stage_seconds"])]:
        raise ValueError("wrong Controller Pak generation or stage time")
    samples = re.findall(r"^MR64 recovery (\d+) (.+)$", text, re.M)
    fields = ("locomotion", "player_x", "player_y", "player_z", "yaw", "pitch", "stage_seconds",
              "health", "score", "lives", "treasure")
    modes = []
    for index, (tick, values) in enumerate(samples):
        row = rows[generation + index + 1]
        if int(tick) != index or row["room"] != "LOWCAVEZ" or values.split() != [row[k] for k in fields]:
            raise ValueError(f"cold recovery mismatch after {index + 1} inputs")
        modes.append(row["locomotion"])
    recovery_ticks = len(modes) - 16
    if recovery_ticks <= 0 or modes != ["6"] * recovery_ticks + ["1"] * 16:
        raise ValueError("expected a continuous recovery followed by 16 ordinary inputs")
    captures = re.findall(r"^MR64 recovery image tick=(\d+) frame=(\d+)$", text, re.M)
    if [int(tick) for tick, _ in captures] != [1, recovery_ticks]:
        raise ValueError("missing recovery or ordinary-play capture")
    if "MR64 DONE ok cold landing recovery" not in text:
        raise ValueError("cartridge did not complete")
    if view_trace:
        pattern = r"^MR64 displayed recovery (\d+) (\d) (\S+) (\S+) (\S+)$"
        host = {int(t): (active, angles) for t, active, *angles in
                re.findall(pattern, view_trace.read_text(), re.M)}
        cart = re.findall(pattern, text, re.M)
        if [int(row[0]) for row in cart] != list(range(20)) or cart[0][1] != "1" or cart[-1][1] != "0":
            raise ValueError("expected the restored camera to finish settling within 20 samples")
        for tick, active, *angles in cart:
            expected_active, expected = host[generation + int(tick) + 1]
            if (active != expected_active or not all(math.isclose(float(x), float(y), abs_tol=.0001)
                                                     for x, y in zip(angles, expected))):
                raise ValueError(f"cold camera orientation differs at {tick}")
    return dict(generation=generation, inputs=len(modes), recovery_ticks=recovery_ticks,
                frames=[int(frame) for _, frame in captures])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trace", type=Path)
    parser.add_argument("log", type=Path)
    parser.add_argument("generation", type=int)
    parser.add_argument("--view-trace", type=Path)
    args = parser.parse_args()
    print(json.dumps(check(args.trace, args.log, args.generation, args.view_trace), indent=2))
