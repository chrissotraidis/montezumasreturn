#!/usr/bin/env python3
"""Extract the ROM's private N64 AI-buffer capture from an ares ISViewer log."""
import argparse
import array
import hashlib
import json
import math
from pathlib import Path
import sys
import wave


def extract(log, destination):
    pcm = bytearray()
    header = None
    complete = False
    for line in log.read_text().splitlines():
        if line.startswith("MR64PCM BEGIN "):
            if header is not None:
                raise ValueError("multiple PCM captures")
            header = [int(value) for value in line.split()[2:]]
            if len(header) != 3 or not (8000 <= header[0] <= 96000) or header[1] != 2 or not (0 < header[2] <= 96000 * 60):
                raise ValueError("invalid PCM header")
        elif line.startswith("MR64PCM DATA "):
            if header is None or complete:
                raise ValueError("PCM data outside a capture")
            pcm.extend(bytes.fromhex(line.split()[2]))
            if len(pcm) > header[1] * header[2] * 2:
                raise ValueError("PCM capture exceeds its declared length")
        elif line == "MR64PCM END":
            complete = True
    if header is None or not complete or len(pcm) != header[1] * header[2] * 2:
        raise ValueError("truncated PCM capture")
    samples = array.array("h")
    samples.frombytes(pcm)
    if sys.byteorder == "little":
        samples.byteswap()
    energy = sum(value * value for value in samples)
    report = dict(rate=header[0], channels=header[1], frames=header[2],
                  seconds=header[2] / header[0], peak=max(abs(value) for value in samples),
                  rms=math.sqrt(energy / len(samples)),
                  clipped=sum(abs(value) >= 32767 for value in samples),
                  ai_pcm_be_sha256=hashlib.sha256(pcm).hexdigest())
    if sys.byteorder == "big":
        samples.byteswap()
    with wave.open(str(destination), "wb") as output:
        output.setparams((header[1], 2, header[0], header[2], "NONE", "not compressed"))
        output.writeframes(samples.tobytes())
    report["wav_sha256"] = hashlib.sha256(destination.read_bytes()).hexdigest()
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    print(json.dumps(extract(args.log, args.destination), indent=2))


if __name__ == "__main__":
    main()
