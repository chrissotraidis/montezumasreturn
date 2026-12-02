"""Branch a private Cat lower-cave controller recording at the first hard landing.

Set MONTE_LOWER_KEYS to the completed native lower-cave fixture's keys.csv
and MONTE_DIZZY_INPUT to coast, drive, turn or pulse. Use the same 8 ms guest clock.
"""
import csv
import os
from pathlib import Path

from verify_native_feedback import KEYS


CASES = {"coast": (), "drive": ("up", "ctrl"), "turn": ("right", "pageup", "space"), "pulse": ("ctrl", "shift")}
case = os.environ["MONTE_DIZZY_INPUT"]
controls = CASES[case]
with Path(os.environ["MONTE_LOWER_KEYS"]).open() as source:
    changes = {int(row["sequence"]): tuple(filter(None, row["held_for_next_tick"].split(":")))
               for row in csv.DictReader(source)}
held = ()
landing = None


def control(frame):
    global held, landing
    row = frame.campaign
    if landing is None:
        if row and row["room"] == "LOWCAVEZ" and row["locomotion"] == "6":
            landing = float(row["stage_seconds"])
        else:
            held = changes.get(frame.sequence, held)
            if any(key not in KEYS for key in held):
                raise ValueError("lower-cave recording ended before the hard landing")
            return held
    if row:
        elapsed = float(row["stage_seconds"]) - landing
        if elapsed >= 3.7:
            return None
        if case == "pulse" and not any(t <= elapsed < t + .15 for t in (.25, 1.25, 2.25, 3.25)):
            return ()
    return controls
