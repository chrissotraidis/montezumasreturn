"""Stage the normal Lair animation bindings for the focused target-ROM check."""
import argparse
from pathlib import Path
import struct

from mr64conv import Converter, WprArchive
from mr64anim import compile_animations
from mr64animprog import compile_programs, value


def stage(archive, destination, encounter=False):
    conv = Converter(WprArchive.open(archive), "UN.LEV", WprArchive.open(archive.with_name("main.wpr")))
    objects, _ = conv.objects(preserve_light_frames=True)
    animations, _ = compile_animations(conv)
    programs, _ = compile_programs(conv)
    instance, = (i for i, t in conv.animation_trees.items() if value(t, "id").upper() == "HOT")
    destination.mkdir(parents=True)
    (destination / "animations.bin").write_bytes(animations)
    (destination / "animprog.bin").write_bytes(programs)
    (destination / "instance.bin").write_bytes(struct.pack(">H", instance))
    if encounter:
        from mr64events import compile_events
        rooms = [conv.room(room) for room in conv.level.rooms]
        collision = [(conv.collision(room), conv.force_zones(room)) for room in conv.level.rooms]
        level, _ = conv._pack_level(rooms, collision)
        events, _, actors, factories, _, _, _ = compile_events(conv, conv.level.rooms)
        for name, data in (("level", level), ("objects", objects), ("events", events), ("actors", actors),
                           ("factories", factories), ("clip-actions", conv.clip_actions)):
            (destination / (name + ".bin")).write_bytes(data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--encounter", action="store_true")
    args = parser.parse_args()
    stage(args.archive, args.destination, args.encounter)
