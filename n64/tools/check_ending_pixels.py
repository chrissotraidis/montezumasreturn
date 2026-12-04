"""Compare the rotating framebuffer grid from every N64 ending picture to a desktop decode."""
import argparse
import json
from pathlib import Path
import re
import subprocess


def picture_samples(text):
    pattern = re.compile(r"MR64 ending pixels frame=(\d+)(?: half=([01]))? rgb=([0-9a-f]+)")
    records = []
    first_half = ""
    for line in text.splitlines():
        line = line.removeprefix("mupen64plus: IS64: ")
        if not line.startswith("MR64 ending pixels "):
            continue
        match = pattern.fullmatch(line)
        if not match or int(match[1]) != len(records):
            raise ValueError("missing or reordered ending picture samples")
        half, rgb = match.group(2, 3)
        if half is None and not first_half and len(rgb) == 288:
            records.append(rgb)
        elif half == "0" and not first_half and len(rgb) == 144:
            first_half = rgb
        elif half == "1" and first_half and len(rgb) == 144:
            records.append(first_half + rgb)
            first_half = ""
        else:
            raise ValueError("invalid ending picture sample length or order")
    if len(records) != 1530 or first_half:
        raise ValueError("incomplete ending picture samples")
    return records


def measure(movie, log):
    import numpy as np

    text = log.read_text()
    playback_passed = "MR64 DONE ok finale played through last frame" in text
    records = picture_samples(text)
    errors = []
    command = ["ffmpeg", "-nostdin", "-v", "error", "-threads", "1", "-i", str(movie), "-an",
               "-fps_mode", "passthrough", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"]
    with subprocess.Popen(command, stdout=subprocess.PIPE) as decoder:
        try:
            for frame, encoded in enumerate(records):
                actual = np.frombuffer(bytes.fromhex(encoded), np.uint8).reshape(6, 8, 3)
                picture = np.frombuffer(decoder.stdout.read(320*192*3), np.uint8).reshape(192, 320, 3)
                grid = picture[(7*frame)%32::32, (11*frame)%40::40]
                errors.append(float(np.abs(actual.astype(np.int16) - grid).mean()))
            if decoder.stdout.read(1) or decoder.wait():
                raise ValueError("ending movie length or decode differs")
        finally:
            decoder.stdout.close()
    mean_error = float(np.mean(errors))
    # Keep the established two-level mean across the movie, and flag a
    # gross error in an individual sparse grid even during a long static shot.
    worst_error = max(errors)
    pixels_passed = mean_error <= 2 and worst_error <= 16
    return dict(passed=playback_passed and pixels_passed, playback_passed=playback_passed,
                pixels_passed=pixels_passed, frames=len(errors), pixels_per_frame=48, mean_rgb_error=mean_error,
                first_frame_above_two=next((i for i, error in enumerate(errors) if error > 2), None),
                frames_above_two=sum(error > 2 for error in errors),
                worst_frame=int(np.argmax(errors)), worst_frame_sample_error=worst_error)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("movie", type=Path)
    parser.add_argument("log", type=Path)
    args = parser.parse_args()
    metrics = measure(args.movie, args.log)
    print(json.dumps(metrics, indent=2))
    raise SystemExit(0 if metrics["passed"] else 1)
