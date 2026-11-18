#!/usr/bin/env python3
"""Compare a synthetic isolated N64 AI effect capture to its original source.

Uses the descriptor's explicit pitch and headroom, with no fitted gain.
Finite cues must become silent after their sample ends. This is codec and
playback evidence, never a native gameplay event-order proof.
"""
import argparse
import array
import hashlib
import json
import math
from pathlib import Path
import struct
import sys
import wave

ROOT = Path(__file__).resolve().parents[2]


def read(path):
    with wave.open(str(path)) as w:
        width, channels, rate = w.getsampwidth(), w.getnchannels(), w.getframerate()
        raw = w.readframes(w.getnframes())
    if width == 1:
        samples = [(s-128)*256 for s in raw]
    elif width == 2:
        samples = array.array("h", raw)
        if sys.byteorder != "little":
            samples.byteswap()
    else:
        raise ValueError("expected PCM8/PCM16")
    return rate, channels, samples


def check(assets, capture, role, max_delay=64):
    metadata = json.loads((assets / "effects.json").read_text())
    cue = next(c for r, c in metadata["player_bindings"] if r == role)
    data = (assets / "effects.bin").read_bytes()
    sample_count, = struct.unpack_from(">H", data, 8)
    sample, flags, volume, pitch, _, _, fade, _ = struct.unpack_from(">2H6f", data, 24+16*sample_count+28*cue)
    if flags & 4:
        raise ValueError("isolated one-shot checker requires a finite cue")
    report = metadata["samples"][sample]
    headroom = 1. if report["midi"] else .125
    key = hashlib.sha256(json.dumps(report["config"], sort_keys=True).encode()).hexdigest()
    reference = ROOT / "build/n64/effects-cache" / key / "effect.wav"
    source_rate, channels, source = read(reference)
    if channels > 1:
        source = [sum(source[i:i+channels])/channels for i in range(0, len(source), channels)]
    rate, output_channels, actual = read(capture)
    if output_channels != 2:
        raise ValueError("expected stereo AI capture")
    stereo_equal = actual[::2] == actual[1::2]
    actual = actual[::2]
    stream_rate = struct.unpack_from(">I", (assets / "effects" / f"s{sample:03d}.wav64").read_bytes(), 8)[0]
    step = int(stream_rate * pitch / rate * 4096) / 4096
    expected = []
    for i in range(len(actual)):
        position = i * step * source_rate / stream_rate
        a = int(position)
        value = source[a] + (source[min(a+1,len(source)-1)]-source[a])*(position-a) if a < len(source) else 0
        ramp = min(i/rate/fade,1) if fade else 1
        expected.append(value*volume*headroom*ramp)

    def compare(lag, stride):
        a, b = max(0,-lag), max(0,lag)
        n = min(len(expected)-a,len(actual)-b)
        xx=xy=yy=error=0.
        for i in range(0,n,stride):
            x,y = expected[a+i], actual[b+i]
            xx+=x*x; xy+=x*y; yy+=y*y; error+=(x-y)**2
        return xy/math.sqrt(xx*yy) if xx and yy else 0, 10*math.log10(xx/error) if xx and error else -999

    delay = max(range(-max_delay,max_delay+1),key=lambda lag: compare(lag,8)[0])
    correlation,snr = compare(delay,1)
    end = math.ceil(len(source)*stream_rate/source_rate/step)+max_delay
    tail_peak = max(map(abs,actual[end:]),default=0)
    tail_frames = max(0,len(actual)-end)
    peak = max(map(abs,actual),default=0)
    passed = stereo_equal and correlation>=.9 and snr>=10 and tail_frames>=128 and tail_peak<=2 and 0<peak<32767
    return dict(passed=passed,synthetic=True,role=role,sample=report["name"],correlation=correlation,
                snr_db=snr,delay_samples=delay,tail_peak=tail_peak,tail_frames=tail_frames,peak=peak,stereo_equal=stereo_equal,
                gain=volume*headroom,pitch=pitch,stream_rate=stream_rate,mixer_step=step,
                source_sha256=hashlib.sha256(reference.read_bytes()).hexdigest(),
                capture_sha256=hashlib.sha256(capture.read_bytes()).hexdigest(),
                tolerance=dict(min_correlation=.9,min_snr_db=10,max_delay=max_delay,max_tail_peak=2))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("assets",type=Path);p.add_argument("capture",type=Path)
    p.add_argument("--role",type=int,default=0)
    args=p.parse_args()
    report=check(args.assets,args.capture,args.role)
    print(json.dumps(report,indent=2))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
