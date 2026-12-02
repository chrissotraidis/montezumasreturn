"""Locate retail soundtrack passages in recorded playback, independently of the mixer cursor."""
import argparse
import json
from pathlib import Path
import subprocess

import numpy as np


def features(path):
    # Use stereo band energy to tolerate ADPCM errors and different output gains.
    raw = subprocess.check_output(["ffmpeg", "-nostdin", "-v", "error", "-i", path,
                                   "-map", "0:a:0", "-ar", "8000", "-ac", "2", "-f", "f32le", "-"])
    samples = np.frombuffer(raw, "<f4").reshape(-1, 2)
    if len(samples) < 160:
        raise ValueError(f"too few audio samples in {path}")
    blocks = samples[:len(samples) // 160 * 160].reshape(-1, 160, 2)
    spectrum = np.abs(np.fft.rfft(blocks * np.hanning(160)[None, :, None], axis=1)) ** 2
    bands = np.add.reduceat(spectrum[:, 1:], [0, 3, 7, 15, 31, 55], axis=1)
    return np.log(np.maximum(bands, 1e-9)).reshape(len(blocks), -1)


def locate(reference, recorded):
    # Each row is 20 ms. Match two seconds at a time within ten seconds of nominal.
    width = 100
    matches = []
    for start in range(100, len(reference) - width + 1, 250):
        passage = reference[start:start + width]
        centered = passage - passage.mean(axis=0)
        norm = np.linalg.norm(centered)
        if norm < 1e-6:
            continue
        best = None
        for index in range(max(0, start - 500), min(start + 500, len(recorded) - width) + 1):
            segment = recorded[index:index + width]
            centered_segment = segment - segment.mean(axis=0)
            denominator = norm * np.linalg.norm(centered_segment)
            if denominator < 1e-9:
                continue
            score = float(np.sum(centered * centered_segment) / denominator)
            if best is None or score > best[0]:
                best = (score, index)
        matches.append(dict(source_s=start / 50,
                            captured_s=None if best is None else best[1] / 50,
                            correlation=None if best is None else round(best[0], 4)))
    return matches


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("retail", type=Path)
    parser.add_argument("recording", type=Path, help="captured audio with the frontend's output rate")
    args = parser.parse_args()
    print(json.dumps(locate(features(args.retail), features(args.recording)), indent=2))
