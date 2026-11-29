"""Verify continuous stereo mixer coverage across the nine earned campaign exits."""
import argparse
import json
import re
from pathlib import Path

from check_audio_counters import check as check_counters


STAGES = ("t1", "rec", "un", "water", "platter", "flingy", "t2", "christ", "wood")


def check(log, chain):
    markers = re.findall(r"^MR64 chain audio stage=(\d+) input=(\d+) frames=(\d+)$",
                         log.read_text(), re.MULTILINE)
    expected = [(index, tick) for index, stage in enumerate(STAGES)
                for tick in (1, chain[stage]["inputs"])]
    if [(int(stage), int(tick)) for stage, tick, _ in markers] != expected:
        raise ValueError("missing or out-of-order campaign audio boundaries")
    frames = [int(value) for _, _, value in markers]
    if any(after <= before for before, after in zip(frames, frames[1:])):
        raise ValueError("mixer stopped or reset between campaign boundaries")
    totals = check_counters(log)
    cache = totals.get("cache", {})
    if (not totals["passed"] or totals["frames"] < frames[-1] or not cache or
            not 0 < cache["audited_samples"] <= 2 * totals["frames"]):
        raise ValueError("incomplete or unclean final stereo mixer audit")
    return {"stages": {stage: frames[2*i+1] - frames[2*i] for i, stage in enumerate(STAGES)},
            "mixer": totals}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    parser.add_argument("chain", type=Path, help="verified New Game check_live_chain.py report")
    args = parser.parse_args()
    print(json.dumps(check(args.log, json.loads(args.chain.read_text())), indent=2))
