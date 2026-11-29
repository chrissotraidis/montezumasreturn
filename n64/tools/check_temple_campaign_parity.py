"""Compare the perfect Temple route in the standalone and assembled cartridges."""

import argparse
from collections import Counter
import json
from pathlib import Path
import re

from PIL import Image, ImageChops

from check_live_finish import perfect_frame_path


EVENTS = ("MR64 live input=", "MR64 residency set ", "MR64 sfx ", "MR64 music ")
START = "MR64 menu new_game stage=0.000000 score=0"


def events_before(log, finish):
    start = log.index(START)
    end = next((i for i in range(start, len(log)) if log[i].startswith(finish)), None)
    if end is None or START in log[start+1:end]:
        raise ValueError(f"missing uninterrupted Temple route ending with {finish}")
    return [line for line in log[start:end] if line.startswith(EVENTS)]


def compare(demo, campaign):
    a = (demo / "log.txt").read_text().splitlines()
    b = (campaign / "log.txt").read_text().splitlines()
    results = "MR64 results base=61450 health=0.699999928 health_points=4000 hats=1 hat_points=0 total=65450"
    if results not in a or "MR64 earned Temple map score=61450 treasure=84/84 hats=1" not in b:
        raise ValueError("missing perfect Temple result")
    last_sample = next((line for line in reversed(a[:a.index(results)])
                        if line.startswith("MR64 live-route samples=")), "")
    finish = re.fullmatch(r"MR64 live-route samples=(\d+) room=SEEYA pos=([-\d.]+),([-\d.]+),([-\d.]+) score=61450 "
                          r"hats=1 treasure=84 stage=([\d.]+)", last_sample)
    if not finish:
        raise ValueError("missing standalone perfect Temple exit sample")
    inputs = int(finish[1])
    chain_prefix = f"MR64 chain t1 {inputs} SEEYA "
    exit_samples = [line.split() for line in b if line.startswith(chain_prefix)]
    if len(exit_samples) != 1:
        raise ValueError("missing unique campaign Temple exit")
    state = exit_samples[0][5:]
    if (len(state) != 9 or state[:3] != list(finish.groups()[1:4]) or state[4] != finish[5]
            or state[5:] != ["0.7000", "61450", "1", "84"]):
        raise ValueError("standalone and campaign Temple exit states differ")
    expected = events_before(a, last_sample)
    actual = events_before(b, chain_prefix)
    if not expected or actual != expected:
        raise ValueError("Temple input, room, sound or music event sequence differs")
    counts = Counter(next(tag for tag in EVENTS if event.startswith(tag)) for event in actual)
    if set(counts) != set(EVENTS):
        raise ValueError("incomplete event coverage")
    prefix = f"MR64 chain image stage=0 input={inputs} "
    marker = next((re.fullmatch(re.escape(prefix) + r"frame=(\d+)", line)
                   for line in b if line.startswith(prefix)), None)
    if not marker:
        raise ValueError("missing campaign results capture")
    pictures = []
    for path in (perfect_frame_path(demo), campaign / f"frame-{marker[1]}.png"):
        with Image.open(path) as image:
            if image.size != (320, 240):
                raise ValueError("expected a 320 by 240 results screen")
            pictures.append(image.convert("RGB"))
    diff = ImageChops.difference(*pictures)
    bounds = diff.getbbox()
    # Only the two choices below the completed stage's score panel change.
    if not bounds or bounds[0] < 90 or bounds[1] < 150 or bounds[2] > 245 or bounds[3] > 190:
        raise ValueError("unexpected standalone versus campaign result screen")
    return {"inputs": inputs, "input_changes": counts[EVENTS[0]], "room_changes": counts[EVENTS[1]],
            "sound_events": counts[EVENTS[2]], "music_events": counts[EVENTS[3]],
            "result_difference_bounds": bounds}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("demo", type=Path, help="standalone perfect Temple ares capture directory")
    parser.add_argument("campaign", type=Path, help="New Game full-chain ares capture directory")
    args = parser.parse_args()
    print(json.dumps(compare(args.demo, args.campaign), indent=2))
