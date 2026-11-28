"""Build a private component fixture from original WOOD objects and WOODX telemetry."""
import argparse
import csv
from pathlib import Path
import struct
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "n64/tools"))
from mr64conv import Converter, WprArchive
from mr64factory import discover, object_trees, value
from mr64lighting import compile_scene_lights


def prepare(disc, native, out):
    conv = Converter(WprArchive.open(disc / "wood.wpr"), "WOOD.LEV", WprArchive.open(disc / "main.wpr"))
    conv.preserve_light_frames = True
    discover(conv)
    names = (("DIZZY", "DLIGHT"), ("EXPLODE", "MEXLIGHT"))
    entries = []
    for i, (owner, child) in enumerate(names):
        spec, = (s for s in conv.factory_specs if value(s["product"], "id").upper() == owner)
        tree, = (t for _, key, t in object_trees(conv.library, spec["product"], spec["room"], spec["product_key"])
                 if key in conv.projectile_light_keys and value(t, "id").upper() == child)
        entries.append(dict(event=2*i+1, room=0, parent=2*i, instance=2*i+1, tree=tree, projectile=True))
    out.mkdir(parents=True, exist_ok=False)
    (out / "lights.bin").write_bytes(compile_scene_lights(entries, [conv.level.rooms[0]], 4, body_frames=True))

    frames = {}
    selected = {name for pair in names for name in pair}
    with (native / "entities.csv").open() as file:
        for row in csv.DictReader(file):
            if row["home_room"] == "MROOMX" and row["id"] in selected:
                tick = frames.setdefault(int(row["tick"]), {})
                assert row["id"] not in tick
                tick[row["id"]] = row
    output = bytearray(b"MR64HP01")
    with (native / "campaign.csv").open() as file:
        ticks = list(csv.DictReader(file))
    output.extend(struct.pack(">I", len(ticks)))
    for index, row in enumerate(ticks, start=1):
        assert int(row["tick"]) == index
        output.extend(struct.pack(">f", float(row["sim_dt"])))
        tick = frames.get(index, {})
        for owner, child in names:
            actor, light = tick.get(owner), tick.get(child)
            assert bool(actor) == bool(light)
            if actor:
                assert actor["active"] == light["active"]
                record = (1 + int(light["active"]), *(float(actor[k]) for k in "xyz"),
                          *(float(light["world_" + k]) for k in "xyz"))
            else:
                record = (0,) * 7
            output.extend(struct.pack(">I6f", *record))
    (out / "native.bin").write_bytes(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("disc", "native", "out"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    prepare(args.disc, args.native, args.out)
