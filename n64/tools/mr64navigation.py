"""Pack the original walkable area for scared land enemies and their contact penalties."""

import math
import struct
from n64.tools.mr64gameplay import surface_rows
from n64.tools.mr64factory import value


def navigation_assets(conv, actors):
    bindings = []
    damage_actors = []
    data = bytearray(actors)
    for index, tree in enumerate(conv.combat_trees):
        if value(tree, "controller_type").lower() != "land":
            continue
        if value(tree, "texture_penalty_death", "true").lower() == "false":
            damage_actors.append(index)
        if (value(tree, "behavior").lower() == "scared" and
                value(tree, "is_enemy", "false").lower() == "true" and
                value(tree, "guard_mode", "false").lower() != "true"):
            bindings.append((index, tree))
    if not bindings and not damage_actors:
        return actors

    level = conv.level_name.rsplit(".", 1)[0].upper()
    areas = {}
    if bindings and level + ".IDX" in conv.entries:
        for line in conv.archive.read(level + ".IDX").decode("latin-1").splitlines():
            before, sep, after = line.partition("#")[0].partition(":")
            if sep:
                for room in after.upper().split():
                    areas.setdefault(room, []).append(before.upper().split()[0])
    records = []
    for index, tree in bindings:
        room_index = struct.unpack_from(">h", actors, 16 + 124*index + 18)[0]
        room = conv.level.rooms[room_index].name
        choices = areas.get(room, ())
        if len(choices) != 1:
            conv.warnings.append(f"{room}: scared walker needs a unique navigation area")
            continue
        name = choices[0]
        fields = {}
        for line in conv.archive.read(name + ".HDR").decode("latin-1").splitlines():
            key, sep, val = line.partition(":")
            if sep:
                fields[key.strip().lower()] = val.split()
        width, height = map(int, fields["map_size"])
        ox, _, oz = map(float, fields["org_point"])
        sx, _, sz = map(float, fields["skip"])
        cx, cz = map(int, fields["org_cell"])
        plane = int(value(tree, "area_plane", "0"))
        lo = float(value(tree, "retreat_time_lo", "9"))
        hi = float(value(tree, "retreat_time_hi", "17"))
        grid = conv.archive.read(name + ".MAP")
        if (fields["version"] != ["5"] or not 0 < width <= 65535 or not 0 < height <= 65535 or
                len(grid) != ((width+1)//2)*height or not 0 <= plane <= 7 or
                not 0 <= cx < width or not 0 <= cz < height or
                not all(map(math.isfinite, (ox, oz, sx, sz, lo, hi))) or
                min(sx, sz) <= 0 or not 0 <= lo <= hi):
            raise ValueError(f"unsupported walker navigation area {name}")
        records.append(struct.pack(">6H6f", index, plane, width, height, cx, cz,
                                   ox, oz, sx, sz, lo, hi) + grid)
    if not records and not damage_actors:
        return actors
    data[14] = 1
    for index in damage_actors:
        data[16 + 124*index + 21] |= 32
    rates = []
    if damage_actors:
        penalties = {f[0]: float(f[4]) for f in surface_rows(conv, level, ".SAT") if len(f) >= 5}
        names = {f[0]: f[1] for f in surface_rows(conv, level, ".TSM") if len(f) >= 2}
        if not all(map(math.isfinite, penalties.values())):
            raise ValueError("invalid land actor contact penalty")
        rates = [max(0., penalties.get(names.get(n, "DEFAULT"), penalties.get("DEFAULT", 0.)))
                 for n, _ in conv.images]
    return bytes(data) + struct.pack(">4s2H", b"NAV1", len(records), len(rates)) + struct.pack(f">{len(rates)}f", *rates) + b"".join(records)
