"""Check the direct retail Cat Caves fall and the audio recorded before and after landing."""
from array import array
import csv
from itertools import chain
from pathlib import Path
import sys
import wave


def check_native(directory, room, minimum, maximum, silent, *, level="rec", entrance="SEEYA"):
    with (directory / "campaign.csv").open(newline="") as stream:
        rows = csv.DictReader(stream)
        first = next(rows, None)
        if not first or first["room"] != entrance or not 0 <= float(first["stage_seconds"]) <= .1:
            raise ValueError(f"native {level} run must start at the {entrance} entrance")
        for last in chain((first,), rows):
            if last["level"] != level or last["state"] != "3" or last["replay"] != "0":
                raise ValueError("unexpected native opening level, state or replay")
    with (directory / "keys.csv").open(newline="") as stream:
        keys = [r["held_for_next_tick"] for r in csv.DictReader(stream)]
        if keys != ["", "stop"]:
            raise ValueError("native reference requires neutral input through the capture")
    seconds = float(last["stage_seconds"])
    if last["room"] != room or not minimum <= seconds <= maximum:
        raise ValueError(f"expected native Cat recording to end in {room} at {minimum}–{maximum} seconds")
    with wave.open(str(directory / "audio.wav"), "rb") as wav:
        rate, frames = wav.getframerate(), wav.getnframes()
        if (wav.getnchannels(), wav.getsampwidth()) != (2, 2) or rate != 48000 or frames < seconds * rate:
            raise ValueError("incomplete native stereo capture")
        samples = array("h", wav.readframes(frames))
        if len(samples) != 2 * frames:
            raise ValueError("truncated native stereo capture")
    if sys.byteorder == "big":
        samples.byteswap()
    peak = max(map(abs, samples))
    if (peak == 0) != silent:
        raise ValueError(f"unexpected native audio in {room}")
    return dict(room=room, stage_seconds=seconds, audio_frames=frames, peak=peak)


def cat_opening_reference(quiet: Path, landed: Path):
    return [check_native(quiet, "SEEYA", 2.0, 2.25, True),
            check_native(landed, "DWAYZ", 3.25, 4.0, False)]

def halls_opening_reference(quiet: Path, landed: Path):
    return [check_native(quiet, "WSTART", 2.0, 2.25, True, level="wood", entrance="DROPIN"),
            check_native(landed, "WSTART", 3.25, 4.0, False, level="wood", entrance="DROPIN")]
