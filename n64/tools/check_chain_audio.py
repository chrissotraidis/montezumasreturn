"""Verify continuous stereo mixer coverage across the nine earned campaign exits."""
import argparse
import json
import re
from pathlib import Path

from check_audio_counters import check as check_counters


STAGES = ("t1", "rec", "un", "water", "platter", "flingy", "t2", "christ", "wood")


def ending_drain(text, require_tail=False):
    last = list(re.finditer(r"^MR64 campaign ending frame=1529 seconds=[\d.]+ audio=[\d.]+$", text, re.M))
    drain = list(re.finditer(r"^MR64 campaign ending audio queue=(\d+) remaining=(\d+) drained=(\d+)$", text, re.M))
    done = list(re.finditer(r"^MR64 campaign ending presented=1530$", text, re.M))
    if not (len(last) == len(drain) == len(done) == 1
            and last[0].end() < drain[0].start() < done[0].start()):
        raise ValueError("expected one ending queue report between the last picture and movie completion")
    queued, remaining, drained = map(int, drain[0].groups())
    if remaining or drained != 1:
        raise ValueError("ending audio did not drain before returning to Halls")
    report = {"queued_before_wait": queued, "remaining": remaining}
    tails = list(re.finditer(r"^MR64 ending tail .*?$", text, re.M))
    if tails or require_tail:
        if len(tails) != 1 or not last[0].end() < tails[0].start() < drain[0].start():
            raise ValueError("expected one FIFO tail observation after the last picture")
        tail = re.fullmatch(r"MR64 ending tail queued=(\d+) silence_submitted=([01]) soundtrack_remaining=(\d+)",
                            tails[0].group())
        if not tail:
            raise ValueError("malformed FIFO tail observation")
        total, silence, soundtrack = map(int, tail.groups())
        if total > silence or soundtrack != remaining or (silence and not queued):
            raise ValueError("soundtrack buffers still queued or inconsistent silence count")
        report.update(final_queue=total, silence_submitted=bool(silence))
    return report


def check(log, chain, require_ending_drain=False, require_tail=False):
    text = log.read_text()
    markers = re.findall(r"^MR64 chain audio stage=(\d+) input=(\d+) frames=(\d+)$",
                         text, re.MULTILINE)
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
    report = {"stages": {stage: frames[2*i+1] - frames[2*i] for i, stage in enumerate(STAGES)},
            "mixer": totals}
    if require_ending_drain or require_tail:
        report["ending"] = ending_drain(text, require_tail)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    parser.add_argument("chain", type=Path, help="verified New Game check_live_chain.py report")
    parser.add_argument("--require-ending-drain", action="store_true",
                        help="also verify the final movie buffer drain on instrumented cartridges")
    parser.add_argument("--require-tail", action="store_true", help="also require the final FIFO occupancy and silence receipt")
    args = parser.parse_args()
    print(json.dumps(check(args.log, json.loads(args.chain.read_text()), args.require_ending_drain, args.require_tail), indent=2))
