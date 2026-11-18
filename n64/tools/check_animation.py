#!/usr/bin/env python3
"""Compare the portable C sampler with the Python KIP decoder on private data."""
import argparse
import json
from pathlib import Path
import struct
import subprocess

from mr64conv import Converter, ROOT
from src.formats.kip import parse_kip, sample
from src.formats.wpr import WprArchive


def matrix(q):
    x, y, z, w = q
    raw = (1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w),
            2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w),
            2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y))
    return tuple(raw[3*j+i] for i in range(3) for j in range(3))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("assets", type=Path)
    parser.add_argument("--archive", type=Path, default=ROOT / "local/retail-us/DATA/t1.wpr")
    args = parser.parse_args()
    binary = ROOT / "build/n64/animation_probe"
    subprocess.run(["clang", "-std=c2x", "-O2", "-ffp-contract=off", "-Wall", "-Werror",
                    "-I" + str(ROOT / "n64/engine"), str(ROOT / "n64/host/animation_probe.c"),
                    str(ROOT / "n64/engine/animation.c"), "-o", str(binary)], check=True)
    archive = WprArchive.open(args.archive)
    main = WprArchive.open(args.archive.with_name("main.wpr"))
    conv = Converter(archive, "T1.LEV", main)
    conv.objects()
    metadata = json.loads((args.assets / "manifest.json").read_text())["animations"]
    data = (args.assets / "animations.bin").read_bytes()
    queries, expected = [], []
    for index, body in enumerate(metadata["clip_models"]):
        name, frames, tracks, fps, offset = struct.unpack_from(">8sHHfI", data, 16 + 20 * index)
        name = name.rstrip(b"\0").decode()
        for source in (archive, main):
            try:
                animation = parse_kip(source.read(name + ".KIP"))
                break
            except KeyError:
                pass
        nodes = conv.object_skeletons[body].nodes
        for j in range(tracks):
            node, = struct.unpack_from(">H", data, offset + 16 * j)
            part = nodes[node].part
            track = next((t for t in animation.tracks if t.name == part), None)
            if track is None:
                track = next((t for t in animation.tracks if t.name[2:] == part[2:]),None)
            if track is None:
                # Independent check against the authored numeric index.
                ordinal=[i for i,n in enumerate(nodes) if n.part].index(node)
                track=next(t for t in animation.tracks if t.index==ordinal)
            for frame in (0., (frames - 1) * .371, float(frames - 1)):
                # The engine receives an IEEE single-precision frame.
                frame, = struct.unpack("f", struct.pack("f", frame))
                pos, q = sample(track, frame)
                queries.append(f"{index} {node} {frame}\n")
                expected.append((*matrix(q), *pos))
    result = subprocess.run([str(binary), str(args.assets / "animations.bin")],
                            input="".join(queries), text=True, capture_output=True, check=True)
    actual = [tuple(map(float, line.split())) for line in result.stdout.splitlines()]
    error = max(abs(a - e) for row, ref in zip(actual, expected) for a, e in zip(row, ref))
    passed = len(actual) == len(expected) and error < .0001
    print(json.dumps(dict(passed=passed, clips=metadata["clips"], samples=len(actual),
                          max_component_error=error, tolerance=.0001,
                          unmatched_tracks=metadata["unmatched_tracks"]), indent=2))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
