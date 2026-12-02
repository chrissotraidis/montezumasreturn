"""Recover the five Temple treasure sounds from overlapping stereo gameplay captures."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import struct
import sys
import wave

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.formats.wpr import WprArchive


def pcm(source, channels):
    with wave.open(source, "rb") as stream:
        if stream.getsampwidth() != 2 or stream.getnchannels() != channels:
            raise ValueError("unexpected PCM format")
        frames = stream.readframes(stream.getnframes())
        return stream.getframerate(), np.frombuffer(frames, dtype="<i2").astype(float).reshape(-1, channels)


def check(archive, assets, report, captures):
    windows = {row["name"]: row for row in json.loads(report.read_text())["windows"]}
    parts = []
    for name in ("second_pickup", "fifth_pickup"):
        raw = (captures / (name + ".wav")).read_bytes()
        if hashlib.sha256(raw).hexdigest() != windows[name]["audio"]["wav_sha256"]:
            raise ValueError(f"{name} capture differs from its extraction record")
        parts.append(pcm(io.BytesIO(raw), 2))
    (rate, second), (other_rate, fifth) = parts
    gap = (int(windows["fifth_pickup"]["metadata"]["audio_start"])
           - int(windows["second_pickup"]["metadata"]["audio_start"]))
    if (rate != other_rate or not 0 < gap < len(second)
            or not np.array_equal(second[gap:], fifth[:len(second)-gap])):
        raise ValueError("capture times or overlapping samples disagree")
    audio = np.concatenate((second[:gap], fifth))
    order = [f"NEWPRL1{variant}.WAV" for variant in "BAABC"]
    retail = WprArchive.open(archive)
    templates = {}
    for i, record in enumerate(json.loads((assets / "effects.json").read_text())["samples"]):
        name = record["name"]
        if name not in order:
            continue
        raw = retail.read(name)
        if hashlib.sha256(raw).hexdigest() != record["input_sha256"]:
            raise ValueError(f"retail sample differs from conversion record: {name}")
        source_rate, original = pcm(io.BytesIO(raw), 1)
        stream_rate = struct.unpack_from(">I", (assets / "effects" / f"s{i:03d}.wav64").read_bytes(), 8)[0]
        step = int(stream_rate / rate * 4096) / 4096 * source_rate / stream_rate
        templates[name] = np.interp(np.arange(0, len(original)-1, step), np.arange(len(original)), original[:, 0])
    if set(templates) != set(order):
        raise ValueError("missing Temple pearl sample")

    # Search before the second pickup as the first sound is already ringing.
    # The fifth starts at the final labeled boundary, within one AI buffer.
    lags = np.arange(-(min(map(len, templates.values())) // 2), gap + 512)
    fft_size = 1 << (len(audio) + max(map(len, templates.values())) - 1).bit_length()
    filters = {k: np.fft.rfft(t, fft_size).conj() / np.dot(t, t) for k, t in templates.items()}
    residual = audio.mean(axis=1)
    picks = []
    for _ in order:
        spectrum = np.fft.rfft(residual, fft_size)
        candidates = []
        for name, kernel in filters.items():
            response = np.fft.irfft(spectrum * kernel, fft_size)[lags]
            index = int(np.argmax(response))
            candidates.append((response[index], int(lags[index]), name))
        _, lag, name = max(candidates)
        signal = np.zeros(len(audio))
        start = max(0, lag)
        source = templates[name][max(0, -lag):][:len(signal)-start]
        signal[start:start+len(source)] = source
        residual -= signal * np.dot(residual, signal) / np.dot(signal, signal)
        picks.append((lag, name, signal))
    picks.sort(key=lambda pick: pick[0])
    # Estimate both channels against the original PCM amplitudes. Music and
    # other effects in the same windows remain in the unexplained component.
    gains, _, rank, _ = np.linalg.lstsq(np.column_stack([p[2] for p in picks]), audio, rcond=None)
    results = [dict(sample=name, onset_frames=lag, left=float(g[0]), right=float(g[1]))
               for (lag, name, _), g in zip(picks, gains)]
    passed = (rank == len(order) and [p[1] for p in picks] == order
              and abs(picks[1][0]) <= 512 and abs(picks[-1][0] - gap) <= 512
              and np.all(np.abs(gains - .1) <= .01) and np.all(np.abs(gains[:, 0]-gains[:, 1]) <= .001))
    return dict(passed=bool(passed), rate=rate, expected_gain=.1, pickups=results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("archive", "assets", "av_report", "captures"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    result = check(args.archive, args.assets, args.av_report, args.captures)
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["passed"] else 1)
