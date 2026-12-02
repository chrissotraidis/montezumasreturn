"""Compare a linked finale's picture and sound assets with the original Smacker movie."""
import argparse
from contextlib import ExitStack
import filecmp
import json
from pathlib import Path
import subprocess
import tempfile

import numpy as np
from PIL import Image


def video(source, encoded, captures):
    width, height = 320, 192
    size = width * height * 3
    errors = []
    screens = {}
    with ExitStack() as stack:
        def decode(path, filters):
            command = ["ffmpeg", "-nostdin", "-v", "error", "-threads", "1", "-i", path,
                       "-an", "-vf", filters, "-fps_mode", "passthrough", "-f", "rawvideo",
                       "-pix_fmt", "rgb24", "-"]
            process = stack.enter_context(subprocess.Popen(command, stdout=subprocess.PIPE))
            stack.callback(process.stdout.close)
            return process

        original = decode(source, "scale=320:192:flags=bicubic")
        cartridge = decode(encoded, "null")
        for index in range(1530):
            a = original.stdout.read(size)
            b = cartridge.stdout.read(size)
            if len(a) != size or len(b) != size:
                raise ValueError(f"incomplete ending picture {index}")
            ref = np.frombuffer(a, np.uint8).reshape(height, width, 3).astype(np.int16)
            frame = np.frombuffer(b, np.uint8).reshape(ref.shape)
            errors.append(float(np.abs(ref - frame).mean()))
            if index in (300, 1450):
                with Image.open(captures / f"frame-{index}.png") as screen:
                    if screen.size != (width, height):
                        raise ValueError(f"wrong capture dimensions at {index}")
                    screens[index] = float(np.abs(ref - np.asarray(screen.convert("RGB"))).mean())
        for process in (original, cartridge):
            if process.stdout.read(1) or process.wait():
                raise ValueError("unexpected ending length or decoder failure")
    if max(errors) > 7.1 or max(screens.values()) > 6.3:
        raise ValueError("ending picture differs from retail reference")
    return dict(pictures=len(errors), mean_rgb_error=float(np.mean(errors)), max_rgb_error=max(errors),
                worst_picture=int(np.argmax(errors)), capture_rgb_error=screens)


def audio(source, encoded, converter):
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp) / "final.wav"
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", source, "-map", "0:a:0",
                        "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", base], check=True)
        subprocess.run([converter, "-d", "--wav-resample", "22050", "-o", tmp, base], check=True)
        if not filecmp.cmp(base.with_suffix(".wav64"), encoded, shallow=False):
            raise ValueError("SDK reference decode belongs to a different audio asset")

        def pcm(path):
            raw = subprocess.check_output(["ffmpeg", "-nostdin", "-v", "error", "-i", path,
                                           "-map", "0:a:0", "-ar", "22050", "-ac", "2",
                                           "-f", "s16le", "-"])
            return np.frombuffer(raw, "<i2").reshape(-1, 2).astype(np.float64)

        ref = pcm(source)
        decoded = pcm(base.with_suffix(".vadpcm.wav"))
    if ref.shape != decoded.shape or len(ref) != 2248858:
        raise ValueError("stereo ending duration differs from retail")
    signal = np.sum(ref ** 2, axis=0)
    noise = np.sum((ref - decoded) ** 2, axis=0)
    snr = 10 * np.log10(signal / noise)
    if not np.all(snr > 25):
        raise ValueError(f"ending audio error exceeds reference on channels {snr}")
    return dict(stereo_sample_frames=len(ref), sample_rate=22050, snr_db=snr.tolist())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("retail", type=Path)
    parser.add_argument("ending", type=Path, help="verified cartridge ending assets")
    parser.add_argument("captures", type=Path, help="framebuffers from the same encoded movie")
    parser.add_argument("--converter", default="audioconv64")
    args = parser.parse_args()
    print(json.dumps(dict(video=video(args.retail, args.ending / "FINAL.h264", args.captures),
                          audio=audio(args.retail, args.ending / "FINAL.wav64", args.converter)), indent=2))
