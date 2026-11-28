"""Stage the normal Lair animation bindings for the focused target-ROM check."""
import argparse
from pathlib import Path
import struct

from mr64conv import Converter, WprArchive
from mr64anim import compile_animations
from mr64animprog import compile_programs, value


def stage(archive, destination):
    conv = Converter(WprArchive.open(archive), "UN.LEV", WprArchive.open(archive.with_name("main.wpr")))
    conv.objects(preserve_light_frames=True)
    animations, _ = compile_animations(conv)
    programs, _ = compile_programs(conv)
    instance, = (i for i, t in conv.animation_trees.items() if value(t, "id").upper() == "HOT")
    destination.mkdir(parents=True)
    (destination / "animations.bin").write_bytes(animations)
    (destination / "animprog.bin").write_bytes(programs)
    (destination / "instance.bin").write_bytes(struct.pack(">H", instance))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    stage(args.archive, args.destination)
