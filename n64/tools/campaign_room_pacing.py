"""Attribute full cartridge timing windows to rooms using the matching fixed-input route."""
import argparse
from collections import defaultdict
import csv
import json
from pathlib import Path
import re
from statistics import median


STAGES = ("t1", "rec", "un", "water", "platter", "flingy", "t2", "christ", "wood")
SAMPLE = re.compile(r"MR64 live fps=([\d.]+) stage=([\d.]+) pos=([^,]+),([^,]+),([^ ]+) paused=([01]) hats=(\d+)")
POSE = ("player_x", "player_y", "player_z", "lives")


def summarize(windows):
    values = [fps for fps, start, end in windows]
    lowest, start, end = min(windows)
    longest = current = 0
    longest_range = None
    previous_end = None
    for fps, first, last in windows:
        if fps < 30:
            if current == 0 or first != previous_end + 1:
                current = 0
                run_start = first
            current += 1
            if current > longest:
                longest, longest_range = current, [run_start, last]
        else:
            current = 0
        previous_end = last
    return {"longest_below_30_windows": longest, "longest_below_30_input_range": longest_range,
            "windows": len(values), "below_30": sum(fps < 30 for fps in values),
            "minimum_fps": lowest, "minimum_input_range": [start, end], "median_fps": round(median(values), 3)}


def measure(log, trace, in_progress=False, standalone=False):
    with trace.open(newline="") as source:
        rows = list(csv.DictReader(source))
    if len(rows) < 2:
        raise ValueError("missing host route")
    stage = rows[0]["level"]
    index = STAGES.index(stage)
    if any(r["level"] != stage or int(r["tick"]) != i + 1 for i, r in enumerate(rows)):
        raise ValueError("expected a continuous single-stage host route")
    by_time = {r["stage_seconds"]: i for i, r in enumerate(rows)}
    if len(by_time) != len(rows):
        raise ValueError("host stage clocks must be unique")
    starts = (f"MR64 chain audio stage={index} input=1 frames=",
              f"MR64 chain image stage={index} input=1 frame=")
    stops = (f"MR64 chain audio stage={index} input={len(rows)-1} frames=",
             f"MR64 chain image stage={index} input={len(rows)-1} frame=")
    if standalone:
        if stage != "t1":
            raise ValueError("standalone timing requires a Temple route")
        starts = ("MR64 menu new_game stage=0.000000 score=0",)
        stops = (f"MR64 live-route samples={len(rows)-1} room=SEEYA ",)
    seen_starts = set()
    complete = False
    previous = None
    all_windows = []
    rooms = defaultdict(list)
    with log.open() as stream:
        for line in stream:
            if line.startswith("mupen64plus: IS64: "):
                line = line[len("mupen64plus: IS64: "):]
            if line.startswith(starts):
                start = next(prefix for prefix in starts if line.startswith(prefix))
                # A screenshot-enabled run emits both boundaries on the same input.
                if start in seen_starts or previous is not None or all_windows:
                    raise ValueError("stage restarted during capture")
                seen_starts.add(start)
                continue
            if not seen_starts:
                continue
            if line.startswith(stops):
                complete = True
                break
            if line.startswith(("MR64 chain image stage=", "MR64 chain audio stage=")):
                raise ValueError("cartridge stage boundary differs from the host route")
            if line.startswith("MR64 menu screen="):
                previous = None
            if not line.startswith("MR64 live fps="):
                continue
            if in_progress and not line.endswith("\n"):
                break
            match = SAMPLE.fullmatch(line.rstrip())
            if not match:
                raise ValueError("malformed cartridge timing sample")
            fps, clock, x, y, z, paused, hats = match.groups()
            if paused == "1":
                previous = None
                continue
            current = by_time.get(clock)
            if current is None or [rows[current][field] for field in POSE] != [x, y, z, hats]:
                raise ValueError(f"{stage} cartridge position, lives or clock differs at {clock}")
            if previous is not None:
                if previous >= current:
                    raise ValueError("cartridge clock did not advance")
                window = (float(fps), previous + 1, current)
                all_windows.append(window)
                locations = {r["room"] for r in rows[previous:current+1]}
                if len(locations) == 1:
                    rooms[locations.pop()].append(window)
            previous = current
    if not all_windows or (not complete and not in_progress):
        raise ValueError("missing full timing windows or stage completion")
    return {"stage": stage, "complete": complete, **summarize(all_windows),
            "mixed_room_windows": len(all_windows) - sum(map(len, rooms.values())),
            "rooms": {room: summarize(values) for room, values in sorted(rooms.items())}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    parser.add_argument("trace", type=Path)
    parser.add_argument("--in-progress", action="store_true")
    parser.add_argument("--standalone", action="store_true", help="read a standalone Temple New Game replay")
    args = parser.parse_args()
    print(json.dumps(measure(args.log, args.trace, args.in_progress, args.standalone), indent=2))
