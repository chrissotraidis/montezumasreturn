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
from dataclasses import replace
import hashlib
import json
import math
from pathlib import Path
import shutil
import struct
import sys
import zlib

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from src.formats.temple import (  # noqa: E402
    ResourceError, Texture, parse_3df, parse_level, parse_palette, parse_static_vrx, parse_txl, room_bsp,
)
from src.formats import script  # noqa: E402
from src.formats.wpr import WprArchive, WprError
from n64.tools.mesh_topology import conform_triangles  # noqa: E402

MAGIC = b"MR64LV04"
MAX_SCALE = 512        # model-local units -> int16 vertex units, power of two
ROOM_MAX_SCALE = 1024   # static rooms retain another bit of source precision
SAVE_ROOM_MAX_SCALE = 512  # canonical pre-conforming snapshot identity
CACHE = 70             # Tiny3D vertex cache
TEX_MAX = 64           # longest texture side kept for CI4 in TMEM
NO_TEXTURE = 0xFFFF
DIRECTIONS = 6


def save_asset_signature(dest, *, canonical_level=None, canonical_objects=None, canonical_gameplay=None, swimming=None, inventory=None, bumpers=None, forces=None,
                         scene_lights=None, light_messages=None, particle_lights=None, clip_actions=None, throw_actions=None):
    """Keep render-only room precision/tessellation compatible with existing snapshots.

    The canonical serialization still includes all original geometry, collision,
    links and transforms. Logical asset changes therefore continue to change ID.
    """
    signature = 0
    canonical = {"level": canonical_level, "objects": canonical_objects, "gameplay": canonical_gameplay}
    for bundle in ("level", "objects", "events", "actors", "animations", "animprog", "gameplay",
                   "portals", "factories", "particles", "combat"):
        data = canonical.get(bundle)
        signature = zlib.crc32(data if data is not None else (dest / f"{bundle}.bin").read_bytes(), signature)
    for data in (swimming, inventory, bumpers, forces):
        if data is not None:
            signature = zlib.crc32(data, signature)
    if (scene_lights is None)!=(light_messages is None):
        raise ValueError("scene lighting requires both descriptors and message parameters")
    for data in (scene_lights,light_messages,particle_lights,clip_actions,throw_actions):
        if data is not None:signature=zlib.crc32(data,signature)
    return signature


def intrinsic_frame(props):
    """Body geometry's authored local rotation and offset, independent of OBJSTR."""
    angles = [float(v) for v in props.get("body_rotation", ["0"]*3)]
    offset = [float(v) for v in props.get("body_offset", ["0"]*3)]
    if len(angles)!=3 or len(offset)!=3:
        raise ValueError("body rotation/offset must have three components")
    x,y,z=angles
    cx,sx,cy,sy,cz,sz=math.cos(x),math.sin(x),math.cos(y),math.sin(y),math.cos(z),math.sin(z)
    def mul(a,b):
        return [sum(a[3*i+k]*b[3*k+j] for k in range(3)) for i in range(3) for j in range(3)]
    basis=mul(mul([cy,0,sy,0,1,0,-sy,0,cy],[1,0,0,0,cx,-sx,0,sx,cx]),
              [cz,-sz,0,sz,cz,0,0,0,1])
    return (*basis,*offset)


def face_normal(vertices, face):
    a, b, c = (vertices[i].xyz for i in face.indices)
    ab = [b[i] - a[i] for i in range(3)]
    ac = [c[i] - a[i] for i in range(3)]
    cross = (ab[1]*ac[2] - ab[2]*ac[1], ab[2]*ac[0] - ab[0]*ac[2], ab[0]*ac[1] - ab[1]*ac[0])
    return cross if any(cross) else None


def single(value):
    return struct.unpack(">f", struct.pack(">f", value))[0]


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
        # Keep cutouts crisp: a texel is either opaque or fully clear.
        alpha = image.getchannel("A").point(lambda a: 255 if a >= 128 else 0)
        image.putalpha(alpha)
    return image


def pack_vertices(verts) -> bytes:
    """Tiny3D T3DVertPacked: two vertices per 32 bytes."""
    if len(verts) % 2:
        verts = verts + [verts[-1]]
    out = bytearray()
    for a, b in zip(verts[0::2], verts[1::2]):
        normals=[v[3] if len(v)>3 else 0 for v in (a,b)]
        if any(not isinstance(n,int) or not 0<=n<=0xffff for n in normals):
            raise ValueError("invalid packed material index")
        out += struct.pack(">3hH3hHII2h2h", *a[0], normals[0], *b[0], normals[1], a[1], b[1], *a[2], *b[2])
    return bytes(out)


def txl_transparency(data: bytes) -> dict[str, list[int]]:
    """Base-image texel indices that use palette index 255, per TXL texture."""
    out, pos = {}, 0
    while pos + 12 <= len(data):
        name = data[pos:pos + 8].split(b"\0")[0].decode("latin-1").upper()
        lod, = struct.unpack_from("<I", data, pos + 8)
        size = 1 << lod
        start = pos + 12
        pos = start + ((1 << (2 * (lod + 1))) - 1) // 3
        mask = [i for i, v in enumerate(data[start:start + size * size]) if v == 255]
        if mask:
            out[name] = mask
    return out


def pack_batches(chunks) -> bytes:
    """Batch records as read by n64/engine/level.c, each 8-byte aligned."""
    out = bytearray()
    for tex, verts, tris in chunks:
        out += struct.pack(">HHHH", tex, len(verts), len(tris), 0)
        out += pack_vertices(verts)
        out += bytes(i for tri in tris for i in tri)
        out += bytes(-len(out) % 8)
    return bytes(out)

def pack_prepared(triangles, scale, materials=None):
    chunks = []
    texture = None
    verts, tris, keys = [], [], {}
    for positions, st, payload in triangles:
        tex,rgba=payload[:2]
        if (materials is None and len(payload)!=2) or (materials is not None and len(payload)!=3):
            raise ValueError("material payload requires an explicit dictionary")
        if texture is not None and tex != texture:
            if tris:
                chunks.append((texture, verts, tris))
            verts, tris, keys = [], [], {}
        texture = tex
        packed=[]
        for p,uv in zip(positions,st):
            vertex=(tuple(round(c*scale) for c in p),rgba,tuple(round(v) for v in uv[:2]))
            if materials is not None:
                if len(uv)!=5: raise ValueError("lit vertices require three normal attributes")
                albedo,ambient,diffuse=payload[2]
                vertex+=materials.add(uv[2:],albedo,ambient,diffuse),
            elif len(uv)!=2:
                raise ValueError("unexpected unlit vertex attributes")
            packed.append(vertex)
        if len(verts) + len({k for k in packed if k not in keys}) > CACHE:
            chunks.append((tex, verts, tris))
            verts, tris, keys = [], [], {}
        for vertex in packed:
            if vertex not in keys:
                keys[vertex] = len(verts)
                verts.append(vertex)
        tris.append([keys[vertex] for vertex in packed])
    if tris:
        chunks.append((texture, verts, tris))
    return chunks


def sample_shaft_floor(triangles, source_triangles, sand_texture, scale):
    """Give point lights intermediate samples on the authored sand shaft floors."""
    def with_midpoints(corners):
        return list(corners) + [tuple((a + b) / 2 for a, b in zip(corners[i], corners[(i + 1) % 3]))
                                for i in range(3)]

    # Preserve the edge subdivisions already inserted at room seams.
    source_faces = {tuple(map(tuple, points)) for points, _, payload in source_triangles
                    if payload[0] == sand_texture}
    for positions, attributes, payload in triangles:
        if (payload[0] != sand_texture or tuple(positions) not in source_faces
                or any(uv[3] < 0.99999 for uv in attributes)):
            yield positions, attributes, payload
            continue
        # Bisect the same endpoints the cartridge receives after quantization.
        points = with_midpoints([tuple(round(c * scale) / scale for c in p) for p in positions])
        values = with_midpoints([(round(u), round(v), *normal) for u, v, *normal in attributes])
        for indices in ((0, 3, 5), (3, 1, 4), (5, 4, 2), (3, 4, 5)):
            yield [points[i] for i in indices], [values[i] for i in indices], payload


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
    authored_planes = False
    player_surface_friction = False
    drain_probe = False

    def __init__(self, archive: WprArchive, level_name: str, main: WprArchive | None = None):
        self.level_name = level_name
        self.player_surface_friction = level_name in ("WATER.LEV", "WATERB.LEV", "WATERX.LEV", "BONUS8.LEV")
        self.archive = archive
        self.library = script.Library(archive, *(m for m in (main,) if m))
        self.entries = {e.name for e in archive.entries}
        self.warnings: list[str] = []
        self.level = parse_level(archive.read(level_name), unresolved_links=self.warnings)
        self.palette = parse_palette(archive.read("MAPPAL.PAL"))
        self.txl = parse_txl(archive.read("LEVEL001.TXL"), self.palette)
        # Palette index 255 marks transparent texels; only cutout textures
        # (leaves, feathers, pearls, fire) use it.
        for name, mask in txl_transparency(archive.read("LEVEL001.TXL")).items():
            t = self.txl[name]
            rgba = bytearray(t.rgba)
            for i in mask:
                rgba[4 * i + 3] = 0
            self.txl[name] = Texture(t.width, t.height, bytes(rgba))
        self.textures: dict[str, int] = {}
        self.instance_of: dict[tuple, int] = {}
        self.images: list[tuple[str, Image.Image]] = []
        self._legacy_start_camera = None
        self._legacy_room_chunks = {}
        self._legacy_room_scales = {}
        self._identity_level = None
        self.inputs = {name: hashlib.sha256(archive.read(name)).hexdigest()
                       for name in (level_name, "LEVEL001.TXL", "MAPPAL.PAL")}

    def select_dragonfly_drain_probe(self):
        """Private six-room normal-entry swim probe. Preserve authored room order."""
        names = {"WENTER", "HICHAIR", "DRAIN", "ARCH", "BREATH", "DOME"}
        rooms = [r for r in self.level.rooms if r.name in names]
        if (self.level_name != "WATER.LEV" or {r.name for r in rooms} != names
                or self.level.rooms[0].name != "WENTER"):
            raise ValueError("Dragonfly drain probe requires normal WATER.LEV and its six authored rooms")
        self.level = replace(self.level, rooms=tuple(
            replace(r, neighbors=tuple(n if n in names else None for n in r.neighbors))
            for r in rooms))
        self.drain_probe = True

    def texture(self, name: str | None) -> int:
        if not name or name.upper()=="NULL":
            return NO_TEXTURE
        if name in self.textures:
            return self.textures[name]
        if name in self.txl:
            source = self.txl[name]
        elif name + ".3DF" in self.entries:
            source = parse_3df(self.archive.read(name + ".3DF"), indexed_palette=self.palette)
        else:
            if not self.txl:
                raise ValueError(f"texture {name!r} missing without a loaded fallback texture")
            fallback=next(iter(self.txl))
            self.warnings.append(f"texture {name!r} not found; using first loaded texture {fallback!r}")
            # Native lookup failure selects source table slot zero. Converted
            # images have first-use order, so their index zero can differ.
            index=getattr(self,'_missing_texture_fallback',None)
            if index is None:
                if fallback.upper()=="NULL":
                    index=len(self.images)
                    self.images.append((fallback,shrink(self.txl[fallback])))
                else:
                    index=self.texture(fallback)
                self._missing_texture_fallback=index
            self.textures[name]=index
            return index
        self.textures[name] = len(self.images)
        self.images.append((name, shrink(source)))
        return self.textures[name]

    def batches(self, vertices, faces, scale, offset=(0., 0., 0.), *, conform=False, legacy_out=None,
                material_table=None, normal_for_face=None, shaft_floor=False):
        """Pack bounded batches; room boundaries share existing edge vertices."""
        if material_table is not None and normal_for_face is None:
            raise ValueError("lit geometry requires explicit source normals")
        world = [tuple(v + o for v, o in zip(vx.xyz, offset)) for vx in vertices]
        by_texture: dict[int, list] = {}
        for face in faces:
            by_texture.setdefault(self.texture(face.surface.texture), []).append(face)
        prepared = []
        for tex, tex_faces in by_texture.items():
            w, h = self.images[tex][1].size if tex != NO_TEXTURE else (1, 1)
            limit = 1000 / max(w, h) - 1
            for face in tex_faces:
                color = (1., 1., 1.) if tex != NO_TEXTURE else face.surface.color
                shade = work_shade([world[i] for i in face.indices], face.surface)
                rgba = 0
                for channel in color:
                    rgba = rgba << 8 | max(0, min(255, round(channel * shade * 255)))
                rgba = rgba << 8 | 255
                attributes=[vertices[i].uv for i in face.indices]
                payload=(tex,rgba)
                if material_table is not None:
                    normals=normal_for_face(face)
                    if normals is None:  # Flat room triangle has zero source area.
                        continue
                    if len(normals)==3 and all(isinstance(v,(int,float)) for v in normals):
                        normals=[normals]*3
                    if len(normals)!=3 or any(len(n)!=3 for n in normals):
                        raise ValueError("source normals must match the face corners")
                    attributes=[(*uv,*normal) for uv,normal in zip(attributes,normals)]
                    payload+=(color,face.surface.ambient,face.surface.diffuse),
                source = ([vertices[i].xyz for i in face.indices],attributes)
                for positions, uvs in split_for_uv(source, limit):
                    shift = (math.floor(min(uv[0] for uv in uvs)),math.floor(min(uv[1] for uv in uvs)))
                    st = [((uv[0]-shift[0])*w*32,(uv[1]-shift[1])*h*32,*uv[2:]) for uv in uvs]
                    prepared.append((positions,st,payload))
        legacy = pack_prepared(prepared,scale,material_table)
        if legacy_out is not None:
            legacy_out.extend(legacy)
        chunks = legacy
        if conform:
            geometry = conform_triangles(prepared,scale)
            if shaft_floor:
                geometry = sample_shaft_floor(geometry, prepared, self.textures.get("SAND3"), scale)
            chunks = pack_prepared(geometry,scale,material_table)
        return chunks, sum(len(tris) for _, _, tris in chunks)

    def room(self, room):
        mesh = parse_static_vrx(self.archive.read(room.name + ".VRX"))
        world = [tuple(v + t for v, t in zip(vx.xyz, room.translation)) for vx in mesh.vertices]
        extent = max(abs(c) for vx in mesh.vertices for c in vx.xyz)
        scale = ROOM_MAX_SCALE
        while extent * scale > 32000:
            scale //= 2
        identity_scale = SAVE_ROOM_MAX_SCALE
        while extent * identity_scale > 32000:
            identity_scale //= 2
        camera = (0., 0., 0., 0., 0., 0.)
        if mesh.camera_hint:
            # Same editor-camera reading as scripts/prepare_scene.py: a
            # diagnostic viewpoint. The first room also supplies the live spawn.
            hint = mesh.camera_hint
            yaw = hint[3]
            pitch = hint[4] if len(hint) == 5 else 0.
            if abs(yaw) > 2 * math.pi:
                yaw = math.radians(yaw)
            if abs(pitch) > 2 * math.pi:
                pitch = math.radians(pitch)
            camera = (*(v + t for v, t in zip(hint[:3], room.translation)), yaw, pitch, 1.)
            if abs(hint[3]) > math.tau and room == self.level.rooms[0]:
                # Retail uses the raw spawn yaw as radians. In FIVEJUMP
                # -18.967266 starts Max at -0.117710, not -0.331041.
                self._legacy_start_camera = camera
                camera = (*camera[:3], math.remainder(hint[3], math.tau), *camera[4:])
        lo = [min(p[i] for p in world) for i in range(3)]
        hi = [max(p[i] for p in world) for i in range(3)]
        legacy = []
        materials=getattr(self,'_room_material_table',None)
        if materials is not None:
            zero_area=0
            def normal(face):
                nonlocal zero_area
                cross = face_normal(mesh.vertices, face)
                if cross is not None:
                    return cross
                zero_area+=1
                return None
            chunks,triangles=self.batches(mesh.vertices,mesh.faces,scale,room.translation,conform=True,
                                          material_table=materials,normal_for_face=normal,
                                          shaft_floor=(self.level_name, room.name) in
                                          (("PLATTER.LEV", "APE"), ("REC.LEV", "DWAYZ")))
            if zero_area:
                self.warnings.append(f"{room.name}: omitted {zero_area} zero-area lit draw faces")
            self._room_light_pairs+=sum((len(vertices)+1)//2 for _,vertices,_ in chunks)
        else:
            chunks, triangles = self.batches(mesh.vertices, mesh.faces, scale, room.translation,
                                            conform=True, legacy_out=legacy if scale == identity_scale else None)
        if scale != identity_scale or materials is not None:
            legacy, _ = self.batches(mesh.vertices, mesh.faces, identity_scale, room.translation)
        self._legacy_room_chunks[room.name] = legacy
        self._legacy_room_scales[room.name] = identity_scale
        return lo, hi, camera, scale, chunks, len(mesh.faces), triangles

    def collision(self, room, *, authored=False) -> bytes:
        """World-space triangles with planes for sphere collision (original faces)."""
        mesh = parse_static_vrx(self.archive.read(room.name + ".VRX"))
        if authored:
            _, face_lists = room_bsp(mesh)
            planes = {i: plane for plane, faces in zip(mesh.planes, face_lists) for i in faces}
            translation = tuple(map(single, room.translation))
        out = bytearray()
        for face_index, face in enumerate(mesh.faces):
            if not face.collide:
                continue
            p = [tuple(v + t for v, t in zip(mesh.vertices[i].xyz, room.translation))
                 for i in face.indices]
            e1 = [b - a for a, b in zip(p[0], p[1])]
            e2 = [c - a for a, c in zip(p[0], p[2])]
            n = [e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2],
                 e1[0] * e2[1] - e1[1] * e2[0]]
            length = math.sqrt(sum(v * v for v in n))
            if length < 1e-9:
                continue
            n = [v / length for v in n]
            d = sum(a * b for a, b in zip(n, p[0]))
            tex = self.textures.get(face.surface.texture or "", NO_TEXTURE)
            # Authored bumper objects supply bounce response. TRI_DRUM remains
            # a runtime compatibility path for earlier converted assets only.
            flags = 0
            if authored:
                plane = planes[face_index]
                n = [-single(x) for x in plane.normal]
                point = [single(single(x) + t) for x, t in zip(plane.point, translation)]
                d = sum(a * b for a, b in zip(n, point))
                p = [tuple(single(x) + t for x, t in zip(mesh.vertices[j].xyz, translation))
                     for j in face.indices]
                flags = 0x4000
            out += struct.pack(">9f4fHH", *p[0], *p[1], *p[2], *n, d, tex, flags)
        return bytes(out)

    PORTAL_SIDES = ("north", "south", "east", "west", "up", "down")   # link order

    def portals(self) -> bytes:
        """POR quads per room and link side (portals.bin, MR64PO01): the
        openings the original looks through, smaller than the shared faces."""
        out = bytearray(b"MR64PO01" + struct.pack(">HH", len(self.level.rooms), 0))
        for room in self.level.rooms:
            quads = {}
            name = room.name + ".POR"
            if name in self.entries:
                tree = script.parse(self.archive.read(name).decode("latin-1"))
                world = (tree.find("world_coords") or script.Node("", ["true"])).args[0].lower() == "true"
                for side in self.PORTAL_SIDES:
                    block = tree.find(side)
                    corners = [[float(v) for v in c.args[:3]] for c in (block.children or [])] if block else []
                    if len(corners) == 4:
                        if not world:
                            corners = [[v + t for v, t in zip(c, room.translation)] for c in corners]
                        quads[side] = corners
            for side in self.PORTAL_SIDES:
                corners = quads.get(side)
                out += struct.pack(">I", int(corners is not None))
                out += struct.pack(">12f", *(v for c in (corners or [[0, 0, 0]] * 4) for v in c))
        return bytes(out)

    def force_zones(self, room) -> bytes:
        """Bake directional fields and retain their event keys for enable gates."""
        name = room.name + ".RAT"
        if name not in self.entries:
            return b""
        out = bytearray()
        for ordinal,obj in enumerate(script.objects(script.parse(self.archive.read(name).decode("latin-1")), self.library)):
            props = self.library.resolve(obj)
            if props.get("object_type", [""])[0].lower() != "force_zone":
                continue
            box = script.zone_box(props.get("zone", []))
            kind = props.get("force_field:field_type", [""])[0].lower()
            effect = props.get("force_field:effect_type", [""])[0].lower()
            if box is None or kind != "directional" or effect not in ("velocity", "acceleration"):
                self.warnings.append(f"{room.name}: unsupported force zone {kind}/{effect}")
                continue
            pos, rot, _ = script.object_frame(obj)
            if any(rot):
                self.warnings.append(f"{room.name}: rotated force zone treated as unrotated")
            base = [p + t for p, t in zip(pos, room.translation)]
            lo = [base[i] + min(box[i], box[i + 3]) for i in range(3)]
            hi = [base[i] + max(box[i], box[i + 3]) for i in range(3)]
            if ("force_field:sphere_falloff" in props
                    and self.level_name in ("WATER.LEV", "WATERB.LEV", "WATERX.LEV")):
                center = props.get("force_field:sphere_falloff:center", ())
                radius = props.get("force_field:sphere_falloff:radius", ())
                if len(center) != 3 or len(radius) != 1 or any(rot):
                    raise ValueError("unsupported directional spherical falloff frame")
                values = tuple(base[i] + float(center[i]) for i in range(3)) + (float(radius[0]),)
                if not all(math.isfinite(v) for v in values) or values[3] <= 0:
                    raise ValueError("invalid directional spherical falloff")
                self.force_spheres[(room.name, ordinal)] = values
            direction = [float(v) for v in props["force_field:direction"][:3]]
            drag = float(props.get("force_field:drag_factor", ["1"])[0])
            if not hasattr(self,'static_force_zones'):self.static_force_zones={}
            self.static_force_zones[(room.name,ordinal)]=(self.level.rooms.index(room),len(out)//44)
            extra = script.merge_tree(self.library,obj).find("additional_active_rooms")
            if extra:
                names = {r.name:i for i,r in enumerate(self.level.rooms)}
                destinations = {names[n.args[0].upper()] for n in extra.children or ()
                                if n.args and n.args[0].upper() in names and n.args[0].upper() != room.name}
                for destination in sorted(destinations):
                    self.force_destinations.append(((room.name,ordinal),destination))
            out += struct.pack(">3f3f3ffI", *lo, *hi, *direction, drag,
                               0 if effect == "velocity" else 1)
        return bytes(out)

    def objects(self, *, preserve_light_frames=False) -> tuple[bytes, dict]:
        """Models and placed instances (objects.bin).

        Scene lighting needs meshless LIGHT instances too: their own placement,
        path and model-part attachment cannot be recovered from a parent origin.
        Keep this explicit until normal lighting and its save state are enabled
        together; legacy exports retain their instance numbering and bytes.
        """
        self.preserve_light_frames=preserve_light_frames
        from src.formats.model import parse_model
        from mr64factory import discover
        discover(self)
        from mr64particles import discover as discover_particles
        discover_particles(self)
        self.instance_of = {}
        self.attached_instances = set()
        names = {room.name: i for i, room in enumerate(self.level.rooms)}
        models: dict[str, int] = {}
        model_data: list[tuple[str, list]] = []
        hidden_models: dict[str, int] = {}
        self.object_models = models
        self.object_skeletons = {}
        instances = []
        skipped = {}
        sprite_instances = []
        def add(props, obj, room, parent, keep_frame=False, attachment=-1):
            """Appends a body instance; parent -1 for room objects, -2 when the
            parent has no body (the sub-object is skipped)."""
            body = (props.get("body") or [""])[0].upper()
            mesh = bool(body and body not in ("NULL", "DUMMY"))
            hidden = not mesh or (props.get("body_visible") or ["true"])[0].lower() == "false"
            collide = (props.get("body_collide") or ["false"])[0].lower() == "true"
            sphere = (props.get("body_sphere_collide") or ["false"])[0].lower() == "true"
            hidden_solid = hidden and mesh and collide
            if parent == -2 or (hidden and not (keep_frame or hidden_solid or sphere)):
                return None
            if hidden and not hidden_solid:
                # Invisible parents still define the frame of their children.
                # One empty node keeps the usual rendering layout valid.
                body = "_FRAME"
                if body not in models:
                    models[body] = len(model_data)
                    identity = (1., 0., 0., 0., 1., 0., 0., 0., 1.)
                    model_data.append((body, [(-1, identity, (0., 0., 0.), 1., False, 255, [])], b""))
            # Visibility controls draw batches, independently of solid geometry.
            # Keep separate models when a mesh is both visible and invisible.
            cache = hidden_models if hidden_solid else models
            if body not in cache:
                source = next((a for a in self.library.archives if body + ".VRX" in
                               {e.name for e in a.entries}), None)
                if source is None:
                    skipped[body] = skipped.get(body, 0) + 1
                    return None
                cache[body] = len(model_data)
                model = parse_model(source.read(body + ".VRX"))
                self.object_skeletons[body] = model
                nodes = self.model_nodes(model, visible=False) if hidden_solid else self.model_nodes(model)
                # These NICKPIT platforms have quarter-turn model nodes. Their
                # rendered bounds and the native standing heights agree on the VRX basis.
                row_basis = body in ("PITWALK", "PITJUMP") and self.level_name in (
                    "WATER.LEV", "WATERB.LEV", "WATERX.LEV")
                model_data.append((body, nodes, self.model_collision(model, row_basis=row_basis)))
            pos, rot, scale = script.object_frame(obj)
            if props.get("body_scale"):
                scale = tuple(s * float(b) for s, b in zip(scale, props["body_scale"][:3]))
            # Room objects are placed in the world, sub-objects in their parent's frame.
            where = pos if parent >= 0 else tuple(p + t for p, t in zip(pos, room.translation))
            flags = int(collide) | ((parent + 1) << 16 if parent >= 0 else 0)
            if attachment>=0:
                if attachment>=63: raise ValueError("body-part attachment exceeds six-bit node index")
                flags|=(attachment+1)<<2
            if sphere:
                radius = round(float((props.get("radius") or [".5"])[0]) * 100)
                flags |= 2 | (min(radius, 255) << 8)
            # ADDITIONAL_ACTIVE_ROOMS: rooms whose view also runs this object.
            extra = 0
            for item in (obj.find("additional_active_rooms").children or []) if obj.find("additional_active_rooms") else []:
                key = (item.args[0] if item.args else item.key).upper()
                if key in names:
                    extra |= 1 << names[key]
            if parent >= 0:
                extra |= instances[parent][7]
            frame = intrinsic_frame(props)
            path = self.path(props, room.name)
            if ((props.get("object_type") or [""])[0].lower() == "body_object"
                    and (props.get("can_pickup") or ["false"])[0].lower() == "true"
                    and any(frame[9:])):
                # The path-driven pickup's position getter follows the body
                # origin. BODY_SCALE scales its mesh, not its orbit radius.
                body_scale = tuple(float(v) for v in props.get("body_scale", (1, 1, 1)))
                if len(body_scale) != 3 or any(not math.isfinite(scale) or scale == 0 for scale in body_scale):
                    raise ValueError(f"{room.name}: invalid offset pickup body scale")
                frame = (*frame[:9], *(v / scale for v, scale in zip(frame[9:], body_scale)))
                # An OFFSET can have a fixed angle about its own axis.
                path = [(8, *record[1:3], 0., *record[4:]) if
                        not isinstance(record, bytes) and record[0] == 6 and record[4] else record
                        for record in path]
            if (not hidden and (props.get("object_type") or [""])[0].lower() == "body_object"
                    and (props.get("body_sprite_mode") or ["off"])[0].lower() == "on"):
                sprite_instances.append(len(instances))
            instances.append((cache[body], names[room.name], where, rot, scale,
                              path, flags, extra, frame))
            return len(instances) - 1

        def add_tree(tree, room, key, parent, attachment=-1):
            subs = tree.find("body_subobjects")
            children = [s for s in (subs.children or []) if s.children is not None] if subs else []
            damage=tree.find("object_type")
            keep_zone=bool(damage and damage.args and damage.args[0].lower() in ("damage_zone", "normal_water_zone", "water_zone", "bumper"))
            field=tree.find("force_field")
            keep_zone|=bool(damage and damage.args and damage.args[0].lower()=="force_zone" and
                            (parent>=0 or (field and field.find("field_type") and
                             field.find("field_type").args[0].lower()=="point_radial")))
            keep_light=bool(preserve_light_frames and damage and damage.args and
                            damage.args[0].lower()=="light")
            index = add(script.flatten(tree), tree, room, parent,
                        bool(children) or attachment>=0 or keep_zone or keep_light or
                        (damage and damage.args and damage.args[0].lower()=="factory"), attachment)
            if index is not None:
                self.instance_of[key] = index
                if attachment >= 0 and parent >= 0:
                    self.attached_instances.add(index)
                if damage and damage.args and damage.args[0].lower() in ("normal_water_zone", "water_zone"):
                    from mr64swim import validate_water_frame
                    validate_water_frame(instances,index)
            part=tree.find("body_subobject_body_part")
            node=-1
            if part and part.args and index is not None:
                body=(script.flatten(tree).get("body") or [""])[0].upper()
                skeleton=self.object_skeletons.get(body)
                matches=[i for i,n in enumerate(skeleton.nodes) if n.part==part.args[0].upper()] if skeleton else []
                if len(matches)!=1: raise ValueError(f"unresolved body-part attachment {body}/{part.args[0]}")
                node=matches[0]
            # Animated actors export their first authored part by default.
            # Their synthetic model wrapper is not that frame (native eagle
            # factory constructor positions distinguish the two).
            if not part and children and index is not None and damage and damage.args and damage.args[0].lower()=="intelligent_actor":
                body=(script.flatten(tree).get("body") or [""])[0].upper()
                skeleton=self.object_skeletons.get(body)
                if skeleton:
                    node=next((i for i,n in enumerate(skeleton.nodes) if n.part),-1)
            for k, sub in enumerate(children):
                add_tree(script.merge_tree(self.library, sub), room, (*key, k),
                         index if index is not None else -2,node)

        for room in self.level.rooms:
            rat = room.name + ".RAT"
            if rat not in self.entries:
                continue
            for ordinal, obj in enumerate(script.objects(script.parse(self.archive.read(rat).decode("latin-1")), self.library)):
                tree = script.merge_tree(self.library, obj)
                add_tree(tree, room, (room.name, ordinal), -1)
        for spec in self.factory_specs+self.particle_specs:
            if spec["reuse_key"] is None:
                add_tree(spec["product"], spec["room"], spec["product_key"], -1)
        data = self.pack_objects(model_data, instances)
        self._identity_objects = data if sprite_instances else None
        if sprite_instances:
            # Optional render-only bits after the per-instance active-room masks.
            bits = bytearray(8 * ((len(instances) + 63) // 64))
            for index in sprite_instances:
                bits[index // 8] |= 1 << (index % 8)
            data += bits
        report = {"sprite_instances": len(sprite_instances), "models": len(model_data), "instances": len(instances), "bytes": len(data),
                  "missing_models": skipped}
        return data, report

    @staticmethod
    def pack_objects(model_data, instances):
        header = bytearray(b"MR64OB06" + struct.pack(">HHI", len(model_data), len(instances), 0))
        table_size = 24 * len(model_data)
        inst_size = 288 * len(instances)
        body = bytearray()
        base = len(header) + table_size + inst_size
        table = bytearray()
        for name, nodes, tris in model_data:
            node_offset = base + len(body)
            node_blob = bytearray()
            batch_blob = bytearray()
            batch_base = node_offset + 64 * len(nodes)
            for parent, rotation, translation, scale, collide, depth, chunks in nodes:
                offset = batch_base + len(batch_blob)
                batch_blob += pack_batches(chunks)
                node_blob += struct.pack(">hHBBxx9f3ffI", parent, len(chunks), int(collide), depth,
                                         *rotation, *translation, float(scale), offset)
            body += node_blob + batch_blob
            body += bytes(-len(body) % 8)
            tri_offset = base + len(body)
            body += tris
            body += bytes(-len(body) % 8)
            table += struct.pack(">8sHHIII", name.encode(), len(nodes), 0, node_offset,
                                 tri_offset, len(tris) // 56)
        inst = bytearray()
        for model, room, world, rot, scale, path, flags, _, intrinsic in instances:
            inst += struct.pack(">hhI3f3f3fI", model, room, flags, *world, *rot, *scale, len(path))
            empty = (0, 0, 0., 0., 0., 0., (0., 0., 0.), 0., 0., (0., 0., 0.), 0.)
            for record in list(path) + [empty] * (3 - len(path)):
                if isinstance(record, bytes):
                    inst += record
                    continue
                kind, flags, amp, omega, theta, center, axis, lo, hi, pos, vel = record
                inst += struct.pack(">II4f3f2f3ffI", kind, flags, amp, omega, theta, center, *axis,
                                    lo, hi, *pos, vel, 0)
            inst += struct.pack(">12f",*intrinsic)
        # Header word 12: offset of the per-instance active-room masks (64 bits).
        masks = b"".join(struct.pack(">Q", item[7]) for item in instances)
        struct.pack_into(">I", header, 12, len(header) + len(table) + len(inst) + len(body))
        return bytes(header + table + inst + body + masks)

    PATH_KINDS = {"rocking_rotation": 1, "uniform_rotation": 2, "linear_sin": 3, "bounce": 4,
                  "linear": 5, "offset": 6}

    @staticmethod
    def path_direction_flag(props, prefix, room_name):
        values = props.get(prefix + "direction", ["forward"])
        if len(values) != 1 or values[0].lower() not in ("forward", "forwards", "backward", "backwards"):
            raise ValueError(f"{room_name}: invalid path direction {values!r}")
        return 16 if values[0].lower() in ("backward", "backwards") else 0

    def path(self, props, room_name):
        """Up to three nested path levels (see n64/engine/bodies.h), parent first."""
        levels, prefix = [], "path:"
        while (props.get(prefix + "type") or [""])[0]:
            get = lambda key, default="0": float((props.get(prefix + key) or [default])[0])
            kind = props[prefix + "type"][0].lower()
            if kind == "simple_conveyor":
                levels.append(self.conveyor_path(props, prefix, room_name))
                prefix += "child:"
                continue
            if kind not in self.PATH_KINDS:
                self.warnings.append(f"{room_name}: path type {kind} not supported")
                break
            axis = tuple(float(v) for v in (props.get(prefix + "axis") or ["1", "0", "0"])[:3])
            position = [float(v) for v in (props.get(prefix + "position") or ["0"])[:3]]
            position += [0.] * (3 - len(position))
            flag = lambda key, default: (props.get(prefix + key) or [default])[0].lower() == "true"
            flags = (flag("on", "true") << 0) | (flag("end_stop", "false") << 1) | (flag("loop", "false") << 2)
            flags |= self.path_direction_flag(props, prefix, room_name)
            levels.append((self.PATH_KINDS[kind], flags, get("amplitude"), get("angular_velocity"),
                           get("angular_position"), get("center_angular_position"), axis,
                           get("range_low"), get("range_high"), tuple(position), get("velocity")))
            prefix += "child:"
        # OFFSET has no clock. Apply it before the following rotation in
        # one slot, leaving all three independently advancing clocks intact.
        while len(levels) > 3:
            for index, (offset, rotation) in enumerate(zip(levels, levels[1:])):
                if (not isinstance(offset, bytes) and offset[0] == self.PATH_KINDS["offset"] and
                        not isinstance(rotation, bytes) and rotation[0] == self.PATH_KINDS["uniform_rotation"]):
                    levels[index:index+2] = [(8, *rotation[1:9], offset[9], rotation[10])]
                    break
            else:
                # Translation followed by a translation or rotation fits one
                # record with two angular clocks. Both clocks receive the
                # same path messages and retain their own rates and phases.
                for index, (parent, child) in enumerate(zip(levels, levels[1:])):
                    if isinstance(parent, bytes) or isinstance(child, bytes):
                        continue
                    if parent[0] != 3 or child[0] not in (2, 3) or parent[1] != child[1] or parent[1] & 2:
                        continue
                    kind = 9 if child[0] == 3 else 10
                    levels[index:index+2] = [struct.pack(">II13fI", kind, parent[1],
                        parent[2], parent[3], parent[4], 0, *parent[6],
                        child[2], child[3], child[4], *child[6], 0)]
                    break
                else:
                    if [path[0] for path in levels] != [3, 4, 2, 1]:
                        raise ValueError(f"{room_name}: nested path exceeds three clock slots")
                    self.warnings.append(f"{room_name}: fourth rocking rotation omitted from skull path")
                    return levels[:3]
                continue
        return levels

    @staticmethod
    def conveyor_path(props, prefix, room_name):
        """Kind 7 uses the same 64-byte slot, with a typed capsule payload."""
        def values(key, count):
            result = [float(v) for v in props.get(prefix + key, [])]
            if len(result) != count or not all(math.isfinite(v) for v in result):
                raise ValueError(f"{room_name}: invalid conveyor {key}")
            return result
        def boolean(key, default):
            value = props.get(prefix + key, [default])
            if len(value) != 1 or value[0].lower() not in ("true", "false"):
                raise ValueError(f"{room_name}: invalid conveyor {key}")
            return value[0].lower() == "true"
        rotate, move, start, speed = [values(key, 1)[0] for key in
                                      ("rotate_radius", "move_radius", "position", "velocity")]
        a, b, axis = [values(key, 3) for key in ("center_a", "center_b", "axis")]
        norm = math.sqrt(sum(v*v for v in axis))
        length = math.sqrt(sum((y-x)**2 for x, y in zip(a, b)))
        if rotate <= 0 or move < 0 or norm < 1e-6 or length < 1e-6:
            raise ValueError(f"{room_name}: unsupported conveyor radii/axis/length")
        axis = [v/norm for v in axis]
        if abs(sum(v*(y-x) for v, x, y in zip(axis, a, b))) > 1e-6*length:
            raise ValueError(f"{room_name}: conveyor axis must be perpendicular to length")
        if boolean("end_stop", "false"):
            raise ValueError(f"{room_name}: unsupported conveyor orientation/end stop")
        flags = int(boolean("on", "true")) | (int(boolean("rotate", "true")) << 3)
        flags |= 32 * int(boolean("orient_along_length", "false"))
        flags |= Converter.path_direction_flag(props, prefix, room_name)
        start %= 2*(math.pi*rotate + length)
        return struct.pack(">II13fI", 7, flags, rotate, move, start, speed, *axis, *a, *b, 0)

    def model_collision(self, model, *, row_basis=False) -> bytes:
        """Triangles of colliding parts in model space (rest pose), 56 bytes each."""
        def compose(a, b):
            (ra, ta), (rb, tb) = a, b
            r = tuple(sum(ra[3 * i + k] * rb[3 * k + j] for k in range(3)) for i in range(3) for j in range(3))
            t = tuple(sum(ra[3 * i + k] * tb[k] for k in range(3)) + ta[i] for i in range(3))
            return r, t
        frames, out = [], bytearray()
        for node in model.nodes:
            rotation = (tuple(node.rotation[3*j+i] for i in range(3) for j in range(3))
                        if row_basis else node.rotation)
            local = (rotation, node.translation)
            frames.append(compose(frames[node.parent], local) if node.parent >= 0 else local)
            part = model.parts.get(node.part) if node.part else None
            if part is None or not part.collide:
                continue
            r, t = frames[-1]
            pts = [tuple(sum(r[3 * i + k] * v.xyz[k] for k in range(3)) + t[i] for i in range(3))
                   for v in part.vertices]
            for face in part.faces:
                if not face.collide:
                    continue
                p = [pts[i] for i in face.indices]
                e1 = [b - a for a, b in zip(p[0], p[1])]
                e2 = [c - a for a, c in zip(p[0], p[2])]
                n = [e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2],
                     e1[0] * e2[1] - e1[1] * e2[0]]
                length = math.sqrt(sum(v * v for v in n))
                if length < 1e-9:
                    continue
                n = [v / length for v in n]
                out += struct.pack(">9f4fHH", *p[0], *p[1], *p[2], *n,
                                   sum(a * b for a, b in zip(n, p[0])), self.texture(face.surface.texture), 0)
        return bytes(out)

    def model_nodes(self, model, *, visible=True, material_table=None):
        from mr64factory import model_depths
        nodes = []
        for node, depth in zip(model.nodes,model_depths(model)):
            part = model.parts.get(node.part) if node.part else None
            chunks, scale = [], 1
            if visible and part is not None and part.faces:
                extent = max(abs(c) for vx in part.vertices for c in vx.xyz) or 1.
                scale = MAX_SCALE
                while extent * scale > 32000:
                    scale //= 2
                chunks, _ = self.batches(part.vertices, part.faces, scale, material_table=material_table,
                                         normal_for_face=lambda face: face_normal(part.vertices, face))
            # RenderWare's VRX bases use row vectors; Tiny3D uses columns.
            # Keep this rendering conversion separate from the existing
            # trace-fitted rest-mesh collision approximation above.
            rotation = tuple(node.rotation[3 * j + i] for i in range(3) for j in range(3))
            nodes.append((node.parent, rotation, node.translation, scale,
                          bool(part and part.collide), depth, chunks))
        return nodes

    def _pack_level(self, rooms, payloads, *, authored_contacts=False):
        names = {room.name: i for i, room in enumerate(self.level.rooms)}
        header = bytearray(MAGIC + struct.pack(">HH", len(rooms), len(self.images)))
        for name, image in self.images:
            header += struct.pack(">8sHH", name.encode(), *image.size)
        room_size = 8 + 12 + 2 * DIRECTIONS + 24 + 24 + 4 + 4 + 4 + 8 + 8
        body_start = len(header) + room_size * len(rooms)
        body_start += -body_start % 8
        table, body = bytearray(), bytearray()
        stats = []
        for room, (lo, hi, camera, scale, chunks, faces, drawn), (coll, zones) in zip(self.level.rooms, rooms, payloads):
            offset = body_start + len(body)
            for tex, verts, tris in chunks:
                body += struct.pack(">HHHH", tex, len(verts), len(tris), 0)
                body += pack_vertices(verts)
                body += bytes(i for tri in tris for i in tri)
                body += bytes(-len(body) % 8)
            coll_offset = body_start + len(body)
            body += coll
            zones_offset = body_start + len(body)
            body += zones
            body += bytes(-len(body) % 8)   # the next room's vertices need 8-byte alignment
            links = [names[n] if n else -1 for n in room.neighbors]
            table += struct.pack(">8s3f6h3f3f6ffHHIIIII", room.name.encode(), *room.translation,
                                 *links, *lo, *hi, *camera, float(scale), len(chunks), int(authored_contacts), offset,
                                 coll_offset, len(coll) // 56, zones_offset, len(zones) // 44)
            stats.append({"room": room.name, "triangles": faces, "drawn": drawn,
                          "batches": len(chunks), "vertices": sum(len(v) for _, v, _ in chunks)})
        data = bytes(header + table)
        data += bytes(body_start - len(data)) + body
        return data, stats

    def write(self, dest: Path, *, viewer_only: bool = False, scene_lighting: bool = False, room_lighting=None) -> dict:
        if viewer_only and scene_lighting:raise ValueError("scene lighting requires gameplay event bindings")
        if room_lighting not in (None,'flat'):raise ValueError('unsupported room normal policy')
        if room_lighting and not scene_lighting:raise ValueError('room lighting requires scene controllers')
        self._room_material_table=None;self._room_light_pairs=0
        if room_lighting:
            from n64.tools.mr64lighting import MaterialTable
            self._room_material_table=MaterialTable()
        dest.mkdir(parents=True)
        (dest / "tex").mkdir()
        rooms = [self.room(room) for room in self.level.rooms]
        # Objects add their textures to the shared table, so export them first.
        objects, object_report = self.objects(preserve_light_frames=True) if scene_lighting else self.objects()
        self.force_spheres = {}
        self.force_destinations = []
        self.additional_force_gates = []
        payloads = [(self.collision(room), self.force_zones(room)) for room in self.level.rooms]
        for key, destination in self.force_destinations:
            origin, zone = self.static_force_zones[key]
            record = payloads[origin][1][44*zone:44*(zone+1)]
            room_min, room_max = rooms[destination][:2]
            field_box = struct.unpack_from(">6f", record)
            if any(field_box[axis] > room_max[axis] or field_box[axis+3] < room_min[axis]
                   for axis in range(3)):
                continue
            collision, fields = payloads[destination]
            self.additional_force_gates.append((key,destination,len(fields)//44))
            payloads[destination] = (collision,fields+record)
        output_payloads = payloads
        if self.authored_planes:
            output_payloads = [(self.collision(room, authored=True), zones)
                               for room, (_, zones) in zip(self.level.rooms, payloads)]
        data, stats = self._pack_level(rooms, output_payloads, authored_contacts=self.authored_planes)
        if room_lighting:
            if not 1<=self._room_light_pairs<=8192:raise ValueError('room light scratch exceeds packed-pair budget')
            data=b'MR64LV05'+data[8:]
            (dest/'room-materials.bin').write_bytes(self._room_material_table.binary())
            (dest/'room-lighting.bin').write_bytes(b'MR64RL01'+struct.pack('>II',self._room_light_pairs,0))
        legacy_rooms = []
        for source, record in zip(self.level.rooms, rooms):
            lo, hi, camera, scale, _, faces, _ = record
            if source == self.level.rooms[0] and self._legacy_start_camera is not None:
                camera = self._legacy_start_camera
            chunks = self._legacy_room_chunks[source.name]
            legacy_rooms.append((lo, hi, camera, self._legacy_room_scales[source.name], chunks, faces,
                                 sum(len(tris) for _, _, tris in chunks)))
        # Snapshot identity retains the pre-conforming, 512-scale layout.
        # Drawing precision/topology leaves collision and logical indices
        # unchanged. Actual output integrity remains in the manifest hash.
        self._identity_level, _ = self._pack_level(legacy_rooms, payloads)
        (dest / "level.bin").write_bytes(data)
        (dest / "objects.bin").write_bytes(objects)
        (dest / "portals.bin").write_bytes(self.portals())
        extra = {"viewer_only": True} if viewer_only else self.write_gameplay(dest,scene_lighting=True) if scene_lighting else self.write_gameplay(dest)
        for name, image in self.images:
            image.save(dest / "tex" / f"{name}.png")
        manifest = {
            "schema": 1,
            **({"collision_planes": "authored"} if self.authored_planes else {}),
            **({"diagnostic_scope": "dragonfly_drain_six_rooms"} if self.drain_probe else {}),
            **({'room_lighting':{'normal_policy':'experimental_flat_faces','packed_pairs':self._room_light_pairs,
                 'materials':len(self._room_material_table.records),'objects':'legacy_baked'}} if room_lighting else {}),
            "inputs": self.inputs,
            "level_bin": {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()},
            "textures": [{"name": name, "size": list(image.size)} for name, image in self.images],
            "rooms": stats,
            "objects": object_report,
            **extra,
            "warnings": self.warnings,
        }
        (dest / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
        return manifest

    def write_gameplay(self, dest: Path, *, scene_lighting=False) -> dict:
        from mr64anim import compile_animations
        animations, animation_report = compile_animations(self)
        (dest / "animations.bin").write_bytes(animations)
        from mr64animprog import compile_programs
        programs, program_report = compile_programs(self)
        (dest / "animprog.bin").write_bytes(programs)
        from mr64events import compile_events
        events, event_report, actors, factories, factory_report, particles, particle_report = compile_events(self, self.level.rooms,light_messages=True) if scene_lighting else compile_events(self,self.level.rooms)
        (dest / "events.bin").write_bytes(events)
        if self.throw_actions:
            (dest / "throw-actions.bin").write_bytes(self.throw_actions)
        if self.clip_actions:
            (dest / "clip-actions.bin").write_bytes(self.clip_actions)
        scene_data=message_data=particle_lights=None
        if scene_lighting:
            from mr64lighting import compile_scene_lights
            from mr64factory import is_template
            keys={v:k for k,v in self.event_index.items()}
            entries=[dict(event=i,room=self.event_rooms[i],parent=self.event_parents[i],instance=self.event_instances[i],
                          template=is_template(self,keys[i]), projectile=keys[i] in self.projectile_light_keys, carrier=keys[i] in getattr(self, "carrier_light_keys", ()),tree=tree) for i,tree in enumerate(self.event_trees)]
            scene_data=compile_scene_lights(entries,self.level.rooms,len(entries),body_frames=True,warnings=self.warnings);message_data=self.light_messages
            (dest/'scene-lights.bin').write_bytes(scene_data);(dest/'light-messages.bin').write_bytes(message_data)
            if self.particle_light_bindings:
                from mr64lighting import compile_particle_light_keys
                particle_lights=compile_particle_light_keys(self.particle_light_bindings)
                (dest/'particle-lights.bin').write_bytes(particle_lights)
        from mr64forces import compile_forces
        forces,force_report=compile_forces(self)
        if forces is not None:
            (dest / "forces.bin").write_bytes(forces)
        from mr64inventory import compile_inventory
        inventory, inventory_report=compile_inventory(self)
        if inventory is not None:
            (dest / "inventory.bin").write_bytes(inventory)
        from mr64bumpers import compile_bumpers
        bumpers, bumper_report=compile_bumpers(self)
        if bumpers is not None:
            (dest / "bumpers.bin").write_bytes(bumpers)
        from mr64swim import compile_swim
        swimming, swimming_report=compile_swim(self)
        if swimming is not None:
            (dest / "swimming.bin").write_bytes(swimming)
        from mr64navigation import navigation_assets
        actors = navigation_assets(self, actors)
        (dest / "actors.bin").write_bytes(actors)
        (dest / "factories.bin").write_bytes(factories)
        (dest / "particles.bin").write_bytes(particles)
        from mr64combat import compile_combat
        combat,combat_report=compile_combat(self)
        (dest / "combat.bin").write_bytes(combat)
        from mr64gameplay import compile_gameplay, frictionless_surfaces
        landing_data = bytearray()
        gameplay, gameplay_report = compile_gameplay(self, landing_data=landing_data)
        # Friction supplements existing texture keys and has no saved indices.
        friction = frictionless_surfaces(self, self.level_name, player_coefficients=self.player_surface_friction,
                                        player_ice=self.level_name == "WOOD.LEV")
        gameplay_report["bytes"] += len(friction)
        (dest / "gameplay.bin").write_bytes(landing_data + friction)
        from mr64music import compile_music
        music_report = compile_music(self, dest)
        from mr64effects import compile_effects
        effects_report = compile_effects(self, dest)
        signature = save_asset_signature(dest, canonical_level=self._identity_level, canonical_objects=self._identity_objects, canonical_gameplay=(gameplay + friction if self.player_surface_friction else gameplay),
                                         swimming=swimming, inventory=inventory, bumpers=bumpers,forces=forces,
                                         scene_lights=scene_data,light_messages=message_data,particle_lights=particle_lights,clip_actions=self.clip_actions,throw_actions=self.throw_actions)
        (dest / "saveid.bin").write_bytes(struct.pack(">I",signature))
        return {
            **({"scene_lighting":{"descriptors":int.from_bytes(scene_data[8:10],'big'),
                 "messages":int.from_bytes(message_data[8:10],'big'),"bytes":len(scene_data)+len(message_data),
                 "rendering":"experimental_flat_rooms" if getattr(self,'_room_material_table',None) is not None else "legacy_baked"}} if scene_lighting else {}),
            "events": event_report,
            "forces": force_report,
            "swimming": swimming_report,
            "bumpers": bumper_report,
            "inventory": inventory_report,
            "factories": factory_report,
            "particles": particle_report,
            "animations": animation_report,
            "animation_programs": program_report,
            "combat": combat_report,
            "gameplay": gameplay_report,
            "music": music_report,
            "effects": effects_report,
            "save_asset_id": f"{signature:08x}",
            "save_room_layout": "canonical_pre_conforming",
            "save_level_sha256": hashlib.sha256(self._identity_level).hexdigest()
                if self._identity_level is not None else None,
        }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("archive", type=Path, help="level WPR from the disc, e.g. t1.wpr")
    parser.add_argument("destination", type=Path, help="new output directory")
    parser.add_argument("--level", type=str.upper,
                        help="level record (default: archive basename followed by .LEV)")
    parser.add_argument("--viewer-only", action="store_true",
                        help="export rooms, static objects, portals and textures for the viewer")
    parser.add_argument("--scene-lighting",action="store_true",
                        help="retain light bodies and export authored controllers/messages for gameplay")
    parser.add_argument('--room-lighting',choices=['flat'],help='experimental dynamic room lighting with flat face normals; objects retain baked shading')
    parser.add_argument("--authored-planes", action="store_true",
                        help="use authored partition planes for the experimental Temple player")
    parser.add_argument("--dragonfly-drain-probe", action="store_true",
                        help="private six-room WATER opening probe with authored player friction")
    parser.add_argument("--replace", action="store_true",
                        help="replace an earlier converter output in destination")
    args = parser.parse_args()
    if args.viewer_only and args.scene_lighting:
        parser.error("scene lighting requires gameplay event bindings")
    if args.room_lighting and not args.scene_lighting:parser.error('room lighting requires scene controllers')
    if args.replace and args.destination.exists():
        if not (args.destination / "manifest.json").is_file():
            parser.exit(1, f"{parser.prog}: {args.destination} is not converter output\n")
        shutil.rmtree(args.destination)
    try:
        main_wpr = args.archive.with_name("main.wpr")
        main = WprArchive.open(main_wpr) if main_wpr.exists() else None
        level_name = args.level or args.archive.stem.upper() + ".LEV"
        converter = Converter(WprArchive.open(args.archive), level_name, main)
        converter.authored_planes = args.authored_planes
        if args.dragonfly_drain_probe:
            converter.select_dragonfly_drain_probe()
        converter.executable=args.archive.with_name("wmonte.exe")
        manifest = converter.write(args.destination, viewer_only=args.viewer_only,**({"scene_lighting":True} if args.scene_lighting else {}),
                                   **({'room_lighting':args.room_lighting} if args.room_lighting else {}))
    except (KeyError, ResourceError, WprError, OSError, ValueError) as exc:
        parser.exit(1, f"{parser.prog}: {exc}\n")
    rooms = manifest["rooms"]
    print(f"{len(rooms)} rooms, {sum(r['triangles'] for r in rooms)} triangles, "
          f"{sum(r['vertices'] for r in rooms)} vertices, {len(manifest['textures'])} textures, "
          f"level.bin {manifest['level_bin']['bytes']} bytes, {len(manifest['warnings'])} warnings")
    if args.viewer_only:
        return 0
    music = manifest["music"]
    print(f"music: {len(music['tracks'])} tracks, {music['streamed_bytes']} streamed bytes "
          f"of {music['music_budget_bytes']} budget, {music['metadata_bytes']} metadata bytes")
    effects = manifest["effects"]
    print(f"effects: {len(effects['samples'])} streams, {effects['streamed_bytes']} streamed bytes "
          f"of {effects['effects_budget_bytes']} budget, {effects['metadata_bytes']} metadata bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
