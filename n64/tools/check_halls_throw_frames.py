"""Compare the Halls boss's authored release frames with original projectile births."""
import argparse
import csv
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from mr64conv import Converter, WprArchive
from mr64animprog import definitions
from mr64factory import produced_factories, scene_trees, value
from src.formats import script


def throw_program(disc, layout):
    conv = Converter(WprArchive.open(disc / "wood.wpr"), layout + ".LEV", WprArchive.open(disc / "main.wpr"))
    trees = list(scene_trees(conv))
    room, _, boss = next(entry for entry in trees if value(entry[2], "id").upper() == "MBOSS")
    factories = {value(tree, "id").upper(): tree for _, _, tree in trees if value(tree, "object_type").lower() == "factory"}
    blocks = {}

    def visit(raw):
        node = script.merge_tree(conv.library, raw)
        if node.key in ("throw0_action", "throw1_action", "throw2_action"):
            blocks[node.key] = node
        elif node.key not in ("factory_product_attribs", "body_subobjects"):
            for child in node.children or ():
                if child.children is not None:
                    visit(child)

    visit(boss)
    programs = {}
    for index in range(3):
        name = f"throw{index}"
        spec, = (spec for spec in definitions(conv.library, boss) if name + "_messages" in spec["path"])
        factory, = (target for entry in blocks[name + "_action"].children for target in produced_factories(entry))
        product = factories[factory].find("factory_product_attribs")
        product = script.merge_tree(conv.library, product)
        frame_mode, = (x for x in spec["tree"].find("set_mode").args if ":" in x)
        frame, mode = map(int, frame_mode.split(":"))
        programs[name] = dict(factory=factory, product=value(product, "id").upper(), clip=spec["name"],
                              frame=frame, mode=mode)
    if not all(p["product"] for p in programs.values()):
        raise ValueError("Missing named factory product")
    return room.name, programs


def compare(disc, layout, entities):
    room, programs = throw_program(disc, layout)
    products = {p["product"]: p for p in programs.values()}
    if len(products) != len(programs):
        raise ValueError("Expected a distinct product for each throw action")
    previous_active = {}
    births = []
    crossing = {}
    previous_clip, previous_frame = "", -1
    with entities.open(newline="") as file:
        for row in csv.DictReader(file):
            if row["home_room"].upper() != room.upper():
                continue
            tick, name = int(row["tick"]), row["id"].upper()
            if name == "MBOSS" and row["active"] == "1":
                clip = row["current_clip"].upper()
                frame = float(row["clip_frame"] or 0)
                for p in programs.values():
                    if clip == p["clip"] and frame >= p["frame"] and (
                            previous_clip != clip or previous_frame < p["frame"]):
                        crossing[tick + 1] = (clip, p["frame"])
                previous_clip, previous_frame = clip, frame
            elif name in products and row["active"] == "1":
                if previous_active.get(name) != tick - 1:
                    births.append((tick, name))
                previous_active[name] = tick
    observed = [(tick, products[name]["clip"], products[name]["frame"]) for tick, name in births]
    expected = [(tick, *event) for tick, event in sorted(crossing.items())]
    if not observed or observed != expected or set(previous_active) != set(products):
        raise ValueError(f"Native births {observed} differ from release ticks {expected} or omit a product")
    return dict(layout=layout, room=room, programs=programs, births=births)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("disc", type=Path)
    parser.add_argument("layout", choices=("WOOD", "WOODX"))
    parser.add_argument("entities", type=Path)
    args = parser.parse_args()
    print(json.dumps(compare(args.disc, args.layout, args.entities), indent=2))
