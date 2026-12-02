#!/usr/bin/env python3
"""Compile the retail first-person bodies and opening poses into a private directory."""
import argparse
import json
import struct
from pathlib import Path

from mr64conv import Converter, intrinsic_frame
from mr64lighting import MaterialTable
from mr64anim import NONE, bind_nodes, pack_animations
from src.formats.kip import parse_kip
from src.formats.model import parse_model
from src.formats.wpr import WprArchive


def compile_opening(main, stage, level, dest, all_clips=False):
    conv = Converter(stage, level, main)
    player = conv.library.oat("PLAYER")
    models, instances, clips, bindings = [], [], [], []
    textures = set()
    materials = MaterialTable()
    vertex_pairs = 0
    for prefix, opening, strike in (("", "MNTFALL", "MNTFKICK"), ("arms:", "ARMSROPE", "ARMSHURC")):
        props = {key[len(prefix):]: value for key, value in player.items()
                 if key.startswith(prefix) and ":" not in key[len(prefix):]}
        body = props["body"][0].upper()
        authored = list(dict.fromkeys(entry.upper() for entry in props["body_anim"]))
        if opening not in authored or strike not in authored:
            raise ValueError(f"missing opening or strike animation for player {body}")
        model = parse_model(main.read(body + ".VRX"))
        for part in model.parts.values():
            textures.update(face.surface.texture for face in part.faces if face.surface.texture)
        nodes = conv.model_nodes(model, material_table=materials)
        vertex_pairs += sum((len(vertices) + 1) // 2 for node in nodes for _, vertices, _ in node[-1])
        models.append((body, nodes, b""))
        index = len(instances)
        instances.append((index, 0, (0, 0, 0), (0, 0, 0), (1, 1, 1), [], 0, 0, intrinsic_frame(props)))
        idle_clip = len(clips)

        variants = ["MNTRKICK", "MNTLKICK", "MNTSKICK", "MNTSTOMP"] if not prefix else ["ARMSRHK", "ARMSLHK"]
        if any(name not in authored for name in variants):
            raise ValueError(f"missing directional strike for player {body}")
        selected = [opening, strike, *variants]
        walk = takeoff = stance = idle_clip
        if not prefix:
            movement = ("MNTJUMPY", "MNTRSTAN", "MNTLSTAN", "MNTWALK", "MNTRSH", "MNTLSH")
            if not set(movement) <= set(authored):
                raise ValueError(f"missing jump, standing or gait animation for player {body}")
            takeoff = idle_clip + len(selected)
            stance = takeoff + 1
            walk = stance + 2
            selected.extend(movement)
        # Player-only roles select rest, jump, fall, strike and walking respectively.
        bindings.append((index, (stance, takeoff, idle_clip, idle_clip + 1, walk, NONE)))
        if all_clips:
            selected += [n for n in authored if n not in selected]
        for name in selected:
            animation = parse_kip(main.read(name + ".KIP"))
            bound = bind_nodes(animation, model.nodes)
            if body == "MLEGS" and name == "MNTSKICK":
                # This retail kick names every track differently. The native
                # nine-joint cache uses the clip's authored part indices.
                named = [i for i, node in enumerate(model.nodes) if node.part]
                indices = [track.index for track in animation.tracks]
                if len(named) != 9 or sorted(indices) != list(range(9)):
                    raise ValueError("unexpected side kick skeleton")
                bound = [named[i] for i in indices]
            if NONE in bound or len(set(bound)) != len(bound):
                raise ValueError(f"invalid node bindings for {body}/{name}")
            # Locomotion and attack drive their own frame cursor. The fall
            # and default arm clips use the rates measured during the drop.
            fps = {"MNTFALL": 24, "MNTJUMPY": 60}.get(name, 30)
            clips.append((name, animation.frames, fps, list(zip(bound, animation.tracks))))

    if textures != set(conv.textures) or any("using first loaded texture" in w for w in conv.warnings):
        raise ValueError("player material uses a fallback texture")
    geometry = conv.pack_objects(models, instances)
    poses = pack_animations(clips, bindings)
    dest.mkdir(parents=True, exist_ok=False)
    (dest / "lighting.bin").write_bytes(struct.pack(">I", vertex_pairs) + materials.binary())
    (dest / "objects.bin").write_bytes(geometry)
    (dest / "animations.bin").write_bytes(poses)
    (dest / "tex").mkdir()
    (dest / "textures.bin").write_bytes(b"".join(
        struct.pack(">8sHH", name.encode("ascii"), *image.size) for name, image in conv.images))
    for texture, image in conv.images:
        image.save(dest / "tex" / (texture + ".png"))
    manifest = dict(models=[model[0] for model in models], clips=[clip[0] for clip in clips],
                    textures=[item[0] for item in conv.images])
    (dest / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--all-clips", action="store_true", help="include every player action for pose comparisons")
    args = parser.parse_args()
    compile_opening(WprArchive.open(args.data / "main.wpr"), WprArchive.open(args.data / "t1.wpr"),
                    "T1.LEV", args.output, args.all_clips)
