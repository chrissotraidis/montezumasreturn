"""Measure completed gameplay frames and allocation peaks on the verified New Game route."""
import argparse
import json
import re
from pathlib import Path

from check_chain_audio import STAGES


def check(log, chain):
    marks = re.findall(
        r"^MR64 pacing stage=(\d+) input=(\d+) us=(\d+) submitted=(\d+) completed=(\d+) "
        r"footprint=(\d+) limit=(\d+)$", log.read_text(), re.MULTILINE)
    rows = [tuple(map(int, mark)) for mark in marks]
    expected = [(stage, tick) for stage, name in enumerate(STAGES)
                for tick in sorted({1, 2, chain[name]["inputs"], *range(1000, chain[name]["inputs"], 1000)})]
    if [row[:2] for row in rows] != expected:
        raise ValueError("expected ordered measurements through all nine gameplay exits")
    for i, (_, _, clock, submitted, completed, footprint, limit) in enumerate(rows):
        if limit != 8 * 1024**2 or not 0 < footprint <= limit or not 0 <= submitted - completed <= 3:
            raise ValueError(f"invalid footprint or outstanding presentation count at {rows[i][:2]}")
        if i and (clock <= rows[i-1][2] or submitted < rows[i-1][3] or completed < rows[i-1][4]):
            raise ValueError("hardware clock or frame counters went backwards")
    stages = {}
    for stage, name in enumerate(STAGES):
        first, start, *rest = [row for row in rows if row[0] == stage]
        intervals = []
        previous = start
        for current in rest:
            elapsed = current[2] - previous[2]
            completed = current[4] - previous[4]
            if completed <= 0:
                raise ValueError(f"{name}: no frame completion since input {previous[1]}")
            intervals.append((completed * 1e6 / elapsed, previous[1], current[1]))
            previous = current
        # The second input follows the expensive serial transmission of the
        # entrance screenshot. The last mark precedes the exit screenshot.
        last = rest[-1]
        full_windows = [interval for interval in intervals if interval[2] - interval[1] == 1000]
        fps, begin, end = min(full_windows)
        stages[name] = dict(fps=(last[4] - start[4]) * 1e6 / (last[2] - start[2]),
                            slowest_1000_fps=fps, from_input=begin, through_input=end,
                            completed_frames=last[4] - start[4],
                            transition_footprint=first[5],
                            gameplay_footprint=max(row[5] for row in [start, *rest]))
    return stages


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    parser.add_argument("chain", type=Path, help="verified nine-stage check_live_chain.py report")
    args = parser.parse_args()
    print(json.dumps(check(args.log, json.loads(args.chain.read_text())), indent=2))
