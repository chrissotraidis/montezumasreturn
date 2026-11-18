#!/usr/bin/env python3
"""Compare an AI-buffer music capture with its pre-rendered mono source.

Accounts for the output rate and the initial linear fade. This is a lossy
audio check, not sample identity: defaults require correlation >= .9 and
SNR >= 10 dB after at most 64 output samples of codec/resampler delay.
"""
import argparse
import array
import hashlib
import json
import math
from pathlib import Path
import sys
import struct
import wave

ROOT = Path(__file__).resolve().parents[2]


def music_source(assets, track="ARRIBA.XMI"):
    metadata = json.loads((assets / "music.json").read_text())
    variant = hashlib.sha256(json.dumps(metadata["config"], sort_keys=True).encode()).hexdigest()[:16]
    entry = next(row for row in metadata["tracks"] if row["name"] == track.upper())
    return ROOT / "build/n64/music-cache" / variant / entry["events_sha256"] / "music.wav"


def read(path):
    with wave.open(str(path)) as w:
        if w.getsampwidth() != 2:
            raise ValueError("expected 16-bit PCM")
        rate, channels = w.getframerate(), w.getnchannels()
        samples = array.array("h", w.readframes(w.getnframes()))
    if sys.byteorder != "little":
        samples.byteswap()
    return rate, channels, samples


def check(reference, capture, fade, max_delay, min_correlation, min_snr, offset=0., stream_rate=None):
    source_rate, channels, source = read(reference)
    rate, output_channels, pcm = read(capture)
    if channels != 1 or output_channels != 2 or fade <= 0 or not source or not pcm:
        raise ValueError("expected nonempty mono reference and stereo capture")
    actual = pcm[::2]
    if stream_rate is None:
        compressed = reference.with_suffix(".wav64")
        stream_rate = struct.unpack_from(">I", compressed.read_bytes(), 8)[0] if compressed.exists() else source_rate
    # The pinned libdragon mixer truncates playback steps to twelve fractional
    # bits. Account for that documented rate quantization in long captures.
    step = int(stream_rate / rate * 4096) / 4096
    stereo_equal = actual == pcm[1::2]
    expected = []
    for i in range(len(actual)):
        seconds = offset + i / rate
        position = (offset * rate + i) * step * source_rate / stream_rate
        a = int(position) % len(source)
        b = (a + 1) % len(source)
        value = source[a] + (source[b] - source[a]) * (position - int(position))
        expected.append(value * min(seconds / fade, 1))

    def aligned(lag):
        a, b = max(0, -lag), max(0, lag)
        return a, b, min(len(expected) - a, len(actual) - b)

    def correlate(lag, stride):
        a, b, n = aligned(lag)
        xy = xx = yy = 0.
        for i in range(0, n, stride):
            x, y = expected[a+i], actual[b+i]
            xy += x*y; xx += x*x; yy += y*y
        return xy / math.sqrt(xx * yy) if xx and yy else 0.

    lag = max(range(-max_delay, max_delay + 1), key=lambda offset: correlate(offset, 16))
    correlation = correlate(lag, 1)
    a, b, n = aligned(lag)
    signal = sum(expected[a+i] ** 2 for i in range(n))
    error = sum((expected[a+i] - actual[b+i]) ** 2 for i in range(n))
    snr = 10 * math.log10(signal / error) if signal and error else 999 if signal else -999
    passed = stereo_equal and correlation >= min_correlation and snr >= min_snr
    return dict(passed=passed, frames=n, rate=rate, delay_samples=lag,
                correlation=correlation, snr_db=snr, stereo_equal=stereo_equal,
                stream_rate=stream_rate, mixer_step=step,
                tolerance=dict(min_correlation=min_correlation, min_snr_db=min_snr,
                               max_delay_samples=max_delay, fade_seconds=fade, offset_seconds=offset),
                reference_sha256=hashlib.sha256(reference.read_bytes()).hexdigest(),
                capture_sha256=hashlib.sha256(capture.read_bytes()).hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path)
    parser.add_argument("capture", type=Path)
    parser.add_argument("--fade", type=float, default=2.5)
    parser.add_argument("--offset", type=float, default=0., help="capture start on the rendered music timeline")
    parser.add_argument("--track", default="ARRIBA.XMI", help="track when reference is a converted asset directory")
    parser.add_argument("--max-delay", type=int, default=64)
    parser.add_argument("--min-correlation", type=float, default=.9)
    parser.add_argument("--min-snr", type=float, default=10.)
    args = parser.parse_args()
    if not 0 <= args.max_delay <= 4096:
        parser.error("max-delay must be between 0 and 4096")
    reference = music_source(args.reference, args.track) if args.reference.is_dir() else args.reference
    report = check(reference, args.capture, args.fade, args.max_delay,
                   args.min_correlation, args.min_snr, args.offset)
    print(json.dumps(report, indent=2))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
