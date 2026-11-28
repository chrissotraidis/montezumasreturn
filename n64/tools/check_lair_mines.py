"""Check native HOTTOSS entry, mine overlap and retirement on an earned Lair route."""
import argparse
import csv
from itertools import groupby
import json
from pathlib import Path


def measure(directory):
    with (directory / "campaign.csv").open(newline="") as source:
        ticks = {int(row["tick"]): row for row in csv.DictReader(source)}
    start, finish = next(iter(ticks.values())), next(reversed(ticks.values()))
    if not all(row["campaign_enabled"] == "1" and row["replay"] == "0" for row in (start, finish)):
        raise ValueError("Expected an earned campaign run")
    if not (start["level"] == "un" and start["room"] == "ASTARTT" and
            finish["room"] == "UNDONE" and finish["exit_flag"] == "1" and
            finish["state"] == "4" and int(finish["score"]) == 21200):
        raise ValueError("Expected the normal native Lair route through its authored exit")

    births = {}
    lifetimes, delays = [], []
    throws, peak, previous_clip = 0, 0, ""
    previous_frame = 0.
    toss_time = None
    factory_ticks = 0
    with (directory / "entities.csv").open(newline="") as source:
        # Preserve the ordered entity census. Multiple mine objects can have
        # the same ID in one tick and a later generation may reuse an address.
        for tick, rows in groupby(csv.DictReader(source), lambda row: int(row["tick"])):
            active_clip, frame, mines = "", 0., set()
            for row in rows:
                if row["id"] == "HOT" and row["active"] == "1":
                    active_clip = row["current_clip"]
                    if active_clip:
                        frame = float(row["clip_frame"])
                elif row["id"] == "LAVABALLPARENT":
                    mines.add(row["object"])
                elif row["id"] == "MINEFACT" and row["active"] == "1":
                    if float(row["factory_period"]) != 0:
                        raise ValueError(f"Unexpected periodic mine source at tick {tick}")
                    factory_ticks += 1
            stage = float(ticks[tick]["stage_seconds"])
            step = float(ticks[tick]["sim_dt"])
            if active_clip == "HOTTOSS" and (previous_clip != active_clip or frame < previous_frame):
                toss_time = stage
                throws += 1
            previous_clip, previous_frame = active_clip, frame
            for address in births.keys() - mines:
                life = stage - births.pop(address)
                if abs(life - 8) > step + .002:
                    raise ValueError(f"Unexpected mine lifetime {life} at tick {tick}")
                lifetimes.append(life)
            for address in mines - births.keys():
                if active_clip != "HOTTOSS" or toss_time is None:
                    raise ValueError(f"Mine appeared outside throw at tick {tick}")
                delay = stage - toss_time
                if abs(delay - 3.25) > step + .002:
                    raise ValueError(f"Unexpected throw-to-birth delay {delay} at tick {tick}")
                delays.append(delay)
                births[address] = stage
            peak = max(peak, len(mines))
    if births or throws != len(delays) or len(lifetimes) != throws or peak < 2 or not factory_ticks:
        raise ValueError("Missing throw, overlapping mines, retirement or factory observations")
    return dict(throws=throws, peak_simultaneous_mines=peak, factory_observations=factory_ticks,
                delay_seconds=[min(delays), max(delays)], lifetime_seconds=[min(lifetimes), max(lifetimes)],
                exit_tick=int(finish["tick"]), score=int(finish["score"]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    print(json.dumps(measure(parser.parse_args().run), indent=2))
