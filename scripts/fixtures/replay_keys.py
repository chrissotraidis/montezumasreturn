"""Replay a recorded native campaign run's keyboard trace tick for tick.

MONTE_REPLAY_KEYS names a prior run's keys.csv. Each row gives the keys held
after an original tick; the last row is "stop", which ends the route.
"""
import bisect
import csv
import os

with open(os.environ["MONTE_REPLAY_KEYS"], newline="") as _file:
    _rows = [(int(row["prior_tick"]), row["held_for_next_tick"]) for row in csv.DictReader(_file)]
_ticks = [tick for tick, _ in _rows]


def control(frame):
    index = bisect.bisect_right(_ticks, frame.tick) - 1
    held = _rows[index][1] if index >= 0 else ""
    if held == "stop":
        return None
    return [key for key in held.split(":") if key]
