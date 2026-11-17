#!/usr/bin/env python3
"""Convert a level from the player's disc into N64 engine assets.

Writes into a new directory:
  level.bin      rooms, links, bounds and draw batches (big-endian, see n64/engine/level.h)
  tex/<NAME>.png textures resized for the 4 KB texture cache, for mksprite
  manifest.json  input hashes, output hashes, sizes and conversion warnings
Nothing written here may be committed or distributed.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
import shutil
import struct
import sys

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from src.formats.temple import (  # noqa: E402
    ResourceError, Texture, parse_3df, parse_level, parse_palette, parse_static_vrx, parse_txl,
)
from src.formats.wpr import WprArchive, WprError  # noqa: E402

MAGIC = b"MR64LV02"
MAX_SCALE = 512        # room-local units -> int16 vertex units, power of two
CACHE = 70             # Tiny3D vertex cache
TEX_MAX = 64           # longest texture side kept for CI4 in TMEM
NO_TEXTURE = 0xFFFF
DIRECTIONS = 6


def work_shade(face_xyz, surface) -> float:
    """Diagnostic light shared with ScenePreview until room lights are decoded."""
    a, b, c = face_xyz
    e1 = [j - i for i, j in zip(a, b)]
    e2 = [j - i for i, j in zip(a, c)]
    n = [e1[(i + 1) % 3] * e2[(i + 2) % 3] - e1[(i + 2) % 3] * e2[(i + 1) % 3] for i in range(3)]
    length = math.sqrt(sum(v * v for v in n))
    dot = sum(v * l for v, l in zip(n, (.31, .88, -.35))) / length if length else 0.
    return min(1., max(.15, surface.ambient + surface.diffuse * (.52 + .48 * abs(dot))))


def shrink(texture: Texture) -> Image.Image:
    image = Image.frombytes("RGBA", (texture.width, texture.height), texture.rgba)
    scale = max(1, max(texture.width, texture.height) // TEX_MAX)
    if scale > 1:
        image = image.resize((texture.width // scale, texture.height // scale), Image.BOX)
    return image


def pack_vertices(verts) -> bytes:
    """Tiny3D T3DVertPacked: two vertices per 32 bytes."""
    if len(verts) % 2:
        verts = verts + [verts[-1]]
    out = bytearray()
    for a, b in zip(verts[0::2], verts[1::2]):
        out += struct.pack(">3hH3hHII2h2h", *a[0], 0, *b[0], 0, a[1], b[1], *a[2], *b[2])
    return bytes(out)


def split_for_uv(tri, limit):
    """Split a (positions, uvs) triangle until its UV span fits the N64 range."""
    pos, uv = tri
    span = max(max(c[k] for c in uv) - min(c[k] for c in uv) for k in (0, 1))
    if span <= limit:
        return [tri]
    edges = [(i, (i + 1) % 3) for i in range(3)]
    a, b = max(edges, key=lambda e: max(abs(uv[e[0]][k] - uv[e[1]][k]) for k in (0, 1)))
    c = 3 - a - b
    mid_p = tuple((p + q) / 2 for p, q in zip(pos[a], pos[b]))
    mid_uv = tuple((p + q) / 2 for p, q in zip(uv[a], uv[b]))
    first = [list(pos), list(uv)]
    second = [list(pos), list(uv)]
    first[0][b], first[1][b] = mid_p, mid_uv
    second[0][a], second[1][a] = mid_p, mid_uv
    del c
    return split_for_uv(first, limit) + split_for_uv(second, limit)


class Converter:
    def __init__(self, archive: WprArchive, level_name: str):
        self.archive = archive
        self.entries = {e.name for e in archive.entries}
        self.level = parse_level(archive.read(level_name))
        self.palette = parse_palette(archive.read("MAPPAL.PAL"))
        self.txl = parse_txl(archive.read("LEVEL001.TXL"), self.palette)
        self.textures: dict[str, int] = {}
        self.images: list[tuple[str, Image.Image]] = []
        self.warnings: list[str] = []
        self.inputs = {name: hashlib.sha256(archive.read(name)).hexdigest()
                       for name in (level_name, "LEVEL001.TXL", "MAPPAL.PAL")}

    def texture(self, name: str | None) -> int:
        if not name:
            return NO_TEXTURE
        if name in self.textures:
            return self.textures[name]
        if name in self.txl:
            source = self.txl[name]
        elif name + ".3DF" in self.entries:
            source = parse_3df(self.archive.read(name + ".3DF"), indexed_palette=self.palette)
        else:
            self.warnings.append(f"texture {name!r} not found; drawn flat")
            self.textures[name] = NO_TEXTURE
            return NO_TEXTURE
        self.textures[name] = len(self.images)
        self.images.append((name, shrink(source)))
        return self.textures[name]

    def room(self, room):
        mesh = parse_static_vrx(self.archive.read(room.name + ".VRX"))
        world = [tuple(v + t for v, t in zip(vx.xyz, room.translation)) for vx in mesh.vertices]
        extent = max(abs(c) for vx in mesh.vertices for c in vx.xyz)
        scale = MAX_SCALE
        while extent * scale > 32000:
            scale //= 2
        camera = (0., 0., 0., 0., 0., 0.)
        if mesh.camera_hint:
            # Same editor-camera reading as scripts/prepare_scene.py: a
            # diagnostic viewpoint, not the player's start.
            hint = mesh.camera_hint
            yaw = hint[3]
            pitch = hint[4] if len(hint) == 5 else 0.
            if abs(yaw) > 2 * math.pi:
                yaw = math.radians(yaw)
            if abs(pitch) > 2 * math.pi:
                pitch = math.radians(pitch)
            camera = (*(v + t for v, t in zip(hint[:3], room.translation)), yaw, pitch, 1.)
        lo = [min(p[i] for p in world) for i in range(3)]
        hi = [max(p[i] for p in world) for i in range(3)]
        by_texture: dict[int, list] = {}
        for face in mesh.faces:
            tex = self.texture(face.surface.texture)
            by_texture.setdefault(tex, []).append(face)
        chunks = []
        triangles = 0
        for tex, faces in by_texture.items():
            w, h = self.images[tex][1].size if tex != NO_TEXTURE else (1, 1)
            limit = 1000 / max(w, h) - 1  # the integer shift adds up to one repeat
            verts, tris, keys = [], [], {}
            for face in faces:
                color = (1., 1., 1.) if tex != NO_TEXTURE else face.surface.color
                shade = work_shade([world[i] for i in face.indices], face.surface)
                rgba = 0
                for channel in color:
                    rgba = rgba << 8 | max(0, min(255, round(channel * shade * 255)))
                rgba = rgba << 8 | 255
                source = ([mesh.vertices[i].xyz for i in face.indices],
                          [mesh.vertices[i].uv for i in face.indices])
                for pos3, uv3 in split_for_uv(source, limit):
                    shift = (math.floor(min(u for u, _ in uv3)), math.floor(min(v for _, v in uv3)))
                    packed = []
                    for p, (u, v) in zip(pos3, uv3):
                        st = (round((u - shift[0]) * w * 32), round((v - shift[1]) * h * 32))
                        packed.append((tuple(round(c * scale) for c in p), rgba, st))
                    if len(verts) + len({k for k in packed if k not in keys}) > CACHE:
                        chunks.append((tex, verts, tris))
                        verts, tris, keys = [], [], {}
                    for key in packed:
                        if key not in keys:
                            keys[key] = len(verts)
                            verts.append(key)
                    tris.append([keys[key] for key in packed])
                    triangles += 1
            if tris:
                chunks.append((tex, verts, tris))
        return lo, hi, camera, scale, chunks, len(mesh.faces), triangles

    def write(self, dest: Path) -> dict:
        dest.mkdir(parents=True)
        (dest / "tex").mkdir()
        names = {room.name: i for i, room in enumerate(self.level.rooms)}
        rooms = [self.room(room) for room in self.level.rooms]
        header = bytearray(MAGIC + struct.pack(">HH", len(rooms), len(self.images)))
        for name, image in self.images:
            header += struct.pack(">8sHH", name.encode(), *image.size)
        room_size = 8 + 12 + 2 * DIRECTIONS + 24 + 24 + 4 + 4 + 4
        body_start = len(header) + room_size * len(rooms)
        body_start += -body_start % 8
        table, body = bytearray(), bytearray()
        stats = []
        for room, (lo, hi, camera, scale, chunks, faces, drawn) in zip(self.level.rooms, rooms):
            offset = body_start + len(body)
            for tex, verts, tris in chunks:
                body += struct.pack(">HHHH", tex, len(verts), len(tris), 0)
                body += pack_vertices(verts)
                body += bytes(i for tri in tris for i in tri)
                body += bytes(-len(body) % 8)
            links = [names[n] if n else -1 for n in room.neighbors]
            table += struct.pack(">8s3f6h3f3f6ffHHI", room.name.encode(), *room.translation,
                                 *links, *lo, *hi, *camera, float(scale), len(chunks), 0, offset)
            stats.append({"room": room.name, "triangles": faces, "drawn": drawn,
                          "batches": len(chunks), "vertices": sum(len(v) for _, v, _ in chunks)})
        data = bytes(header + table)
        data += bytes(body_start - len(data)) + body
        (dest / "level.bin").write_bytes(data)
        for name, image in self.images:
            image.save(dest / "tex" / f"{name}.png")
        manifest = {
            "schema": 1,
            "inputs": self.inputs,
            "level_bin": {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()},
            "textures": [{"name": n, "size": list(i.size)} for n, i in self.images],
            "rooms": stats,
            "warnings": self.warnings,
        }
        (dest / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
        return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("archive", type=Path, help="level WPR from the disc, e.g. t1.wpr")
    parser.add_argument("destination", type=Path, help="new output directory")
    parser.add_argument("--level", default="T1.LEV", type=str.upper)
    parser.add_argument("--replace", action="store_true",
                        help="replace an earlier converter output in destination")
    args = parser.parse_args()
    if args.replace and args.destination.exists():
        if not (args.destination / "manifest.json").is_file():
            parser.exit(1, f"{parser.prog}: {args.destination} is not converter output\n")
        shutil.rmtree(args.destination)
    try:
        manifest = Converter(WprArchive.open(args.archive), args.level).write(args.destination)
    except (KeyError, ResourceError, WprError, OSError) as exc:
        parser.exit(1, f"{parser.prog}: {exc}\n")
    rooms = manifest["rooms"]
    print(f"{len(rooms)} rooms, {sum(r['triangles'] for r in rooms)} triangles, "
          f"{sum(r['vertices'] for r in rooms)} vertices, {len(manifest['textures'])} textures, "
          f"level.bin {manifest['level_bin']['bytes']} bytes, {len(manifest['warnings'])} warnings")
    return 0


if __name__ == "__main__":
    sys.exit(main())
