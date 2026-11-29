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
from mr64factory import discover, object_trees, scene_trees, value
from mr64lighting import compile_scene_lights


def prepare(disc, native, out, observed_fades=False, layout="WOODX"):
    if layout == "WOOD" and not observed_fades:
        raise ValueError("The normal Halls fixture requires observed fade fields")
    conv = Converter(WprArchive.open(disc / "wood.wpr"), layout + ".LEV", WprArchive.open(disc / "main.wpr"))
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
    (out / "lights.bin").write_bytes(compile_scene_lights(entries, [conv.level.rooms[0]],
                                                       6 if observed_fades else 4, body_frames=True))

    frames = {}
    selected = {name for pair in names for name in pair}
    with (native / "entities.csv").open() as file:
        for row in csv.DictReader(file):
            if row["home_room"] == ("MROOM" if layout == "WOOD" else "MROOMX") and row["id"] in selected:
                tick = frames.setdefault(int(row["tick"]), {})
                assert row["id"] not in tick
                tick[row["id"]] = row
    output = bytearray(b"MR64HP03" if layout == "WOOD" else b"MR64HP02" if observed_fades else b"MR64HP01")
    previous = {}
    with (native / "campaign.csv").open() as file:
        ticks = list(csv.DictReader(file))
    first_tick = 1
    if layout == "WOOD":
        # Keep a boundary update on each side of the normal boss encounter.
        first_tick = min(frames)-1
        # A respawn can reset the reported sim_dt after its lights have run.
        # The preceding row recorded the timestep already scheduled for this update.
        scheduled = [float(row["next_dt"]) for row in ticks[first_tick-2:max(frames)]]
        ticks = ticks[first_tick-1:max(frames)+1]
    output.extend(struct.pack(">I", len(ticks)))
    if observed_fades:
        boss, = (tree for _, _, tree in scene_trees(conv) if value(tree, "id").upper() == "MBOSS")
        controller = boss.find("landai_message_list")
        for i, (_, child) in enumerate(names):
            params = []
            for action in controller.find(f"throw{i}_action").children:
                targets = action.find("targets")
                if not any(node.args == [child] for node in targets.children or ()):
                    continue
                message, = action.find("action").find("message_list").children
                assert value(message, "contents").lower() == "target_intensity_fraction"
                params.extend((float(value(message, "intensity_fraction")), float(value(message, "period"))))
            assert len(params) == 8
            output.extend(struct.pack(">8f", *params))
    for index, row in enumerate(ticks, start=first_tick):
        assert int(row["tick"]) == index
        output.extend(struct.pack(">f", scheduled[index-first_tick] if layout == "WOOD" else float(row["sim_dt"])))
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
            if observed_fades:
                command = fading = 0
                fraction = target = rate = 0.
                if light:
                    fraction, target, rate = (float(light[k]) for k in ("light_fraction", "light_target", "light_rate"))
                    fading = int(light["light_fading"])
                    old = previous.get(child)
                    if old is None:
                        command = 1
                        assert target == 1
                    elif old[:2] != (target, rate) or (fading and not old[2]):
                        # Identify when the original handler changed targets.
                        # Runtime computes its own rate from authored parameters.
                        command = 2 if abs(target-.35)<1e-6 else (3 if target==1 else 4)
                        assert command != 4 or target == 0
                    previous[child] = target, rate, fading
                else:
                    previous.pop(child, None)
                output.extend(struct.pack(">II3f", command, fading, fraction, target, rate))
    (out / "native.bin").write_bytes(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("disc", "native", "out"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--observed-fades", action="store_true", help="consume original light state telemetry")
    parser.add_argument("--layout", choices=("WOOD", "WOODX"), default="WOODX")
    args = parser.parse_args()
    prepare(args.disc, args.native, args.out, args.observed_fades, args.layout)
