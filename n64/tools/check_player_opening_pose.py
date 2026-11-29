#!/usr/bin/env python3
"""Check the Temple opening limb poses using private retail inputs and native joints."""
import argparse
import csv
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.formats import script
from src.formats.kip import parse_kip
from src.formats.model import parse_model
from src.formats.wpr import WprArchive
from n64.tools.mr64anim import NONE, bind_nodes, pack_animations
from n64.tools.check_animation_reference import check


def verify(archive, native, probe):
    player = script.Library(archive).oat("PLAYER")
    parts = {"PLAYER_LEGS": "", "PLAYER_ARMS": "arms:"}
    observed = {}
    with (native / "animation.csv").open() as trace:
        for row in csv.DictReader(trace):
            owner = row["id"]
            if owner not in parts:
                raise ValueError(f"expected a player-only reference, got {owner}")
            key = owner, row["current"]
            rate = float(row["clip_fps"])
            if observed.setdefault(key, rate) != rate:
                raise ValueError(f"inconsistent clip rate for {key}")
    if {owner for owner, _ in observed} != set(parts):
        raise ValueError("reference must contain both arms and legs")

    clips = []
    for (owner, name), rate in observed.items():
        prefix = parts[owner]
        model = player[prefix + "body"][0]
        if name.lower() not in [clip.lower() for clip in player[prefix + "body_anim"]]:
            raise ValueError(f"{name} is not assigned to {model}")
        nodes = parse_model(archive.read(model + ".VRX")).nodes
        animation = parse_kip(archive.read(name + ".KIP"))
        bound = bind_nodes(animation, nodes)
        if NONE in bound or len(set(bound)) != len(bound):
            raise ValueError(f"{name} has unbound or duplicate tracks")
        clips.append((name, animation.frames, rate, list(zip(bound, animation.tracks))))
    with TemporaryDirectory() as assets:
        path = Path(assets)
        (path / "animations.bin").write_bytes(pack_animations(clips, []))
        return check(native, path, probe, stride=1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("main_wpr", type=Path)
    parser.add_argument("native", type=Path)
    parser.add_argument("probe", type=Path)
    args = parser.parse_args()
    result = verify(WprArchive.open(args.main_wpr), args.native, args.probe)
    print(json.dumps(result, indent=2))
    sys.exit(0 if result["passed"] else 1)
