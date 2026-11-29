"""Compile SAT/TSM contact damage and RAT regeneration zones into gameplay.bin.

MR64GP01: magic; texture/body/regen counts and countdown seconds (four u16).
MR64GP02 retains this layout and uses negative rates for safe landing materials.
Texture damage rates, body damage rates (f32), then regeneration records:
room:i16, reserved:u16, zone min/max, spawn XYZ and facing (ten f32).
Optional MSG1 holds two objective strings. Optional ICE1 follows them and
marks frictionless room textures (low bit first, one bit per texture).
The drain probe appends FRI1 with one pair of big-endian static/kinetic floats per texture.
"""
import math
import struct

from src.formats import script


def compile_gameplay(conv, *, landing_data=None):
    # Bonus 8's native lava landing uses its local mapping. Other stages keep
    # their verified contact tables and existing Pak asset identifiers.
    material_level = conv.level_name if conv.level_name == "BONUS8.LEV" else "MONTE"
    surfaces = {row[0]: max(0., float(row[4]))
                for row in surface_rows(conv, material_level, ".SAT") if len(row) >= 5}
    textures = {row[0]: surfaces.get(row[1], 0.)
                for row in surface_rows(conv, material_level, ".TSM") if len(row) >= 2}
    body_rates = [0.] * (max(conv.instance_of.values(), default=-1) + 1)
    # The old positive-only table remains the Pak identity for these same objects.
    if landing_data is not None:
        safe = {row[0] for row in surface_rows(conv, conv.level_name, ".SAT")
                if len(row) >= 5 and float(row[4]) < 0}
        mapping = {row[0]: row[1] for row in surface_rows(conv, conv.level_name, ".TSM") if len(row) >= 2}
        safe_indices = [i for i, (name, _) in enumerate(conv.images) if mapping.get(name, "DEFAULT") in safe]
    regens = []

    def value(tree, key, default=""):
        n = tree.find(key)
        return n.args[0] if n and n.args else default

    def visit(tree, room, room_index, key):
        instance = conv.instance_of.get(key)
        if instance is not None:
            surface = value(tree, "body_sphere_collide_surface", "DEFAULT").upper()
            body_rates[instance] = surfaces.get(surface, 0.)
            if landing_data is not None and surface in safe:
                safe_indices.append(len(conv.images) + instance)
        if value(tree, "object_type").lower() == "flag_zone" and tree.find("position") and tree.find("zone"):
            box = script.zone_box(tree.find("zone").args)
            if box:
                position, _, _ = script.object_frame(tree)
                base = tuple(a + b for a, b in zip(position, room.translation))
                corners = tuple(box[i] + base[i % 3] for i in range(6))
                spawn = tuple(float(v) + b for v, b in zip(tree.find("position").args[:3], room.translation))
                regens.append((room_index, corners, spawn, float(value(tree, "direction", "0"))))
        subs = tree.find("body_subobjects")
        children = [s for s in (subs.children or []) if s.children is not None] if subs else []
        for i, child in enumerate(children):
            visit(script.merge_tree(conv.library, child), room, room_index, (*key, i))

    for ri, room in enumerate(conv.level.rooms):
        name = room.name + ".RAT"
        if name not in conv.entries:
            continue
        for i, obj in enumerate(script.objects(script.parse(conv.archive.read(name).decode("latin-1")), conv.library)):
            visit(script.merge_tree(conv.library, obj), room, ri, (room.name, i))
    rates = [textures.get(name, surfaces.get("DEFAULT", 0.)) for name, _ in conv.images]
    out = bytearray(b"MR64GP01" + struct.pack(">4H", len(rates), len(body_rates), len(regens), conv.level.timer))
    for rate in rates + body_rates:
        out += struct.pack(">f", rate)
    for room, box, pos, yaw in regens:
        out += struct.pack(">hH10f", room, 0, *box, *pos, yaw)
    if any(conv.level.messages):
        out += b"MSG1"
        for message in conv.level.messages:
            data = message.encode("latin-1")
            if len(data) >= 64 or any(c < 32 for c in data):
                raise ValueError("invalid bonus objective text")
            out += data + b"\0"
    if landing_data is not None:
        landing_data.extend(out)
        landing_data[:8] = b"MR64GP02"
        for index in safe_indices:
            struct.pack_into(">f", landing_data, 16 + index * 4, -1.)
    return bytes(out), dict(regeneration_points=len(regens),
                           damaging_textures=sum(v > 0 for v in rates),
                           damaging_bodies=sum(v > 0 for v in body_rates), bytes=len(out))


def surface_rows(conv, level_name, extension):
    for stem in (level_name.rsplit(".", 1)[0].upper(), "MONTE"):
        name = stem + extension
        for archive in conv.library.archives:
            try:
                lines = archive.read(name).decode("latin-1").splitlines()
            except KeyError:
                continue
            return [fields for line in lines if (fields := line.partition("#")[0].upper().split())]
    return []


def frictionless_surfaces(conv, level_name, *, player_coefficients=False, player_ice=False):
    """Mark static room textures with authored zero kinetic friction."""
    coefficients = {}
    for fields in surface_rows(conv, level_name, ".SAT"):
        if len(fields) >= 3:
            static, kinetic = map(float, fields[1:3])
            if not all(math.isfinite(v) and v >= 0 for v in (static, kinetic)):
                raise ValueError(f"invalid kinetic friction or static friction on {fields[0]}")
            coefficients[fields[0]] = static, kinetic
    mapping = {fields[0]: fields[1] for fields in surface_rows(conv, level_name, ".TSM") if len(fields) >= 2}
    default = coefficients.get("DEFAULT", (.7, .5))
    mask = bytearray((len(conv.images) + 7) // 8)
    table = bytearray()
    for index, (name, _) in enumerate(conv.images):
        static, kinetic = coefficients.get(mapping.get(name, "DEFAULT"), default)
        if player_coefficients or player_ice:
            pair = (static, kinetic) if player_coefficients or kinetic == 0 else (.7, .5)
            table += struct.pack(">ff", *pair)
        if kinetic == 0:
            mask[index // 8] |= 1 << (index % 8)
    ice = b"ICE1" + mask if any(mask) else b""
    return ice + (b"FRI1" + table if table else b"")
