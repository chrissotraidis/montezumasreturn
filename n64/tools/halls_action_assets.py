"""Stage the retail room triggers, controller lists and light parameters for the release probe."""
import argparse
from pathlib import Path

from mr64anim import compile_animations
from mr64animprog import compile_programs
from mr64conv import Converter, WprArchive
from mr64events import compile_events


def stage(disc, destination, layout):
    converter = Converter(WprArchive.open(disc / "wood.wpr"), layout + ".LEV", WprArchive.open(disc / "main.wpr"))
    converter.objects(preserve_light_frames=True)
    compile_animations(converter)
    compile_programs(converter)
    events, *_ = compile_events(converter, converter.level.rooms, light_messages=True)
    destination.mkdir(parents=True)
    for name, data in (("events", events), ("throws", converter.throw_actions), ("lights", converter.light_messages)):
        (destination / (name + ".bin")).write_bytes(data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("disc", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    for layout in ("WOOD", "WOODX"):
        stage(args.disc, args.destination / layout.lower(), layout)
