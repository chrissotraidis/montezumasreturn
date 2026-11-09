#!/usr/bin/env python3
"""Import original WPR room geometry for the native scene diagnostic."""

from __future__ import annotations

import argparse
from dataclasses import asdict
import hashlib
import json
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.formats.temple import (
    ResourceError, parse_3df, parse_level, parse_palette, parse_static_vrx, parse_txl,
    parse_world_portals, room_bsp,
)
from src.formats.wpr import WprArchive, WprError


def prepare(archive: WprArchive, level_name: str, start_room: str | None, dest: Path) -> dict:
    level = parse_level(archive.read(level_name))
    start = next((room for room in level.rooms if room.name == start_room), None)
    if start is None:
        if start_room is not None:
            raise ResourceError(f"{level_name} has no room {start_room!r}")
        start = level.rooms[0]
    palette = parse_palette(archive.read("MAPPAL.PAL"))
    textures = parse_txl(archive.read("LEVEL001.TXL"), palette)
    archive_entries = {e.name for e in archive.entries}

    grouped = {}
    missing = set()
    room_metadata = []
    camera = None
    for room in level.rooms:
        mesh = parse_static_vrx(archive.read(room.name + ".VRX"))
        root, _ = room_bsp(mesh)
        portal_name = room.name + ".POR"
        portals = (parse_world_portals(archive.read(portal_name)) if portal_name in archive_entries
                   else ())
        room_metadata.append({
            **asdict(room),
            "bsp_root": root,
            "portals": [asdict(portal) for portal in portals],
            "vertices": len(mesh.vertices),
            "triangles": len(mesh.faces),
            "planes": len(mesh.planes),
        })
        if room.name == start.name:
            hint = mesh.camera_hint
            xyz = hint[:3] if hint else (0., 0., 0.)
            position = [v + offset for v, offset in zip(xyz, room.translation)]
            yaw = hint[3] if hint else 0.
            pitch = hint[4] if hint and len(hint) == 5 else 0.
            # Some editor angles look like degrees, others like radians.
            # This is a preview camera convention, not a recovered player spawn.
            if abs(yaw) > 2 * math.pi:
                yaw = math.radians(yaw)
            camera = {"position": position, "yaw": yaw, "pitch": pitch, "hint": hint}

        for face in mesh.faces:
            surface = face.surface
            name = surface.texture
            if name and name not in textures:
                if name + ".3DF" in archive_entries:
                    textures[name] = parse_3df(
                        archive.read(name + ".3DF"), indexed_palette=palette
                    )
                else:
                    missing.add(name)
                    name = None
            vertices = grouped.setdefault(name, [])
            a, b, c = [mesh.vertices[index] for index in face.indices]
            edge1 = [j - i for i, j in zip(a.xyz, b.xyz)]
            edge2 = [j - i for i, j in zip(a.xyz, c.xyz)]
            normal = [edge1[(i + 1) % 3] * edge2[(i + 2) % 3] -
                      edge1[(i + 2) % 3] * edge2[(i + 1) % 3] for i in range(3)]
            length = math.sqrt(sum(n * n for n in normal))
            # Two-sided work light to make the diagnostic legible before the
            # original room light and portal visibility rules are implemented.
            dot = sum(n * light for n, light in zip(normal, (.31, .88, -.35))) / length if length else 0.
            shade = min(1., max(.15, surface.ambient + surface.diffuse * (.52 + .48 * abs(dot))))
            # The retail CANNY scene uses brown texture colors despite
            # the editor's green clump COLOR. Use COLOR for flat faces only.
            base_color = (1., 1., 1.) if name else surface.color
            rgb = [max(0., min(1., channel * shade)) for channel in base_color]
            for vertex in (a, b, c):
                vertices.extend(value + offset for value, offset in zip(vertex.xyz, room.translation))
                vertices.extend(vertex.uv)
                vertices.extend(rgb)

    dest.mkdir(mode=0o700)
    groups = []
    for name, vertices in grouped.items():
        texture = None
        if name:
            image = textures[name]
            index = len(groups)
            filename = f"texture-{index}.rgba"
            with (dest / filename).open("xb") as out:
                out.write(image.rgba)
            texture = {"name": name, "filename": filename, "width": image.width, "height": image.height}
        groups.append({"vertices": vertices, "texture": texture})
    scene = {
        "schema": 1,
        "level": level_name,
        "room": start.name,
        "camera": camera,
        "groups": groups,
        "rooms": room_metadata,
        "unresolved_textures": sorted(missing),
        "input": {
            key: hashlib.sha256(archive.read(key)).hexdigest()
            for key in (level_name, "LEVEL001.TXL", "MAPPAL.PAL")
        },
    }
    with (dest / "scene.json").open("x", encoding="utf-8") as out:
        json.dump(scene, out, separators=(",", ":"), allow_nan=False)
    return scene


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--level", default="T1.LEV", type=str.upper)
    parser.add_argument("--room", type=str.upper)
    args = parser.parse_args()
    try:
        scene = prepare(WprArchive.open(args.archive), args.level, args.room, args.destination)
    except (KeyError, ResourceError, WprError, OSError) as exc:
        parser.exit(1, f"{parser.prog}: {exc}\n")
    print(f"{scene['level']}: {len(scene['rooms'])} rooms, "
          f"{sum(room['triangles'] for room in scene['rooms'])} triangles; "
          f"preview camera: {scene['room']}; {len(scene['unresolved_textures'])} unresolved texture token(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
