"""Read static rooms, level topology and texture data from the U.S. retail game."""

from __future__ import annotations

from dataclasses import dataclass, replace
import math
import re
import struct


class ResourceError(ValueError):
    """An invalid or unsupported level resource."""


ASSET_NAME = re.compile(r"[a-zA-Z0-9_!()~\-]{1,8}")
MAX_TEXT = 4 * 1024 * 1024
MAX_TEXTURE_LOD = 10
MAX_TEXTURES = 1024
MAX_CLUMP_VERTICES = 65535


@dataclass(frozen=True)
class Room:
    name: str
    translation: tuple[float, float, float]
    neighbors: tuple[str | None, ...]


@dataclass(frozen=True)
class Level:
    rooms: tuple[Room, ...]
    movies: dict[str, str]
    timer: int = 0
    messages: tuple[str, str] = ("", "")


@dataclass(frozen=True)
class Vertex:
    xyz: tuple[float, float, float]
    uv: tuple[float, float]


@dataclass(frozen=True)
class Surface:
    texture: str | None = None
    color: tuple[float, float, float] = (1., 1., 1.)
    ambient: float = 0.
    diffuse: float = 1.
    opacity: float = 1.
    specular: float = 0.
    refraction: bool = False


@dataclass(frozen=True)
class Face:
    indices: tuple[int, int, int]
    next_coplanar_face: int
    surface: Surface
    collide: bool = True


@dataclass(frozen=True)
class Plane:
    normal: tuple[float, float, float]
    point: tuple[float, float, float]
    children: tuple[int, int]
    face_heads: tuple[int, int]
    root: bool


@dataclass(frozen=True)
class Mesh:
    vertices: tuple[Vertex, ...]
    faces: tuple[Face, ...]
    planes: tuple[Plane, ...]
    camera_hint: tuple[float, ...] | None


@dataclass(frozen=True)
class Texture:
    width: int
    height: int
    rgba: bytes


def _text(data: bytes) -> str:
    if len(data) > MAX_TEXT:
        raise ResourceError("text resource exceeds size limit")
    # Preserve occasional opaque byte tokens in the original mesh.
    return (data[:-1] if data.endswith(b"\x1a") else data).decode("latin-1")


def _asset_name(name: str) -> str:
    if not ASSET_NAME.fullmatch(name):
        raise ResourceError(f"invalid asset name: {name!r}")
    return name.upper()


def _floats(tokens: list[str]) -> tuple[float, ...]:
    values = tuple(float(token) for token in tokens)
    if not all(math.isfinite(n) and abs(n) <= 1e7 for n in values):
        raise ResourceError("non-finite or excessive coordinate/value")
    return values


def parse_level(data: bytes, *, unresolved_links: list[str] | None = None) -> Level:
    """When collecting unresolved links, use the native loader's empty slot."""
    rooms = {}
    movies = {}
    timer = 0
    messages = ["", ""]
    for line_no, line in enumerate(_text(data).splitlines(), 1):
        fields = line.partition("#")[0].split()
        if not fields:
            continue
        op, *args = fields
        op = op.upper()
        try:
            if op == "ROOM" and len(args) == 10:
                name = _asset_name(args[0])
                if name in rooms:
                    raise ResourceError(f"duplicate room {name}")
                neighbors = tuple(None if item.upper() == "NULL" else _asset_name(item)
                                  for item in args[4:])
                rooms[name] = Room(name, _floats(args[1:4]), neighbors)
            elif op in {"MESSAGE", "MESSAG1"} and len(args) == 1:
                messages[int(op == "MESSAG1")] = args[0].replace("x", " ")
            elif op == "TIMER" and len(args) == 1:
                timer = int(args[0])
                if not 1 <= timer <= 65535:
                    raise ResourceError("TIMER outside cartridge clock range")
            elif op in {"PREFLICL", "POSTFLIC", "POSTFLIC_PERFECT"} and len(args) == 1:
                if args[0].upper() == "NULL":
                    movies.pop(op, None)
                    continue
                stem, sep, extension = args[0].partition(".")
                if sep != "." or extension.upper() != "FLM":
                    raise ResourceError("invalid FLM reference")
                movies[op] = _asset_name(stem) + ".FLM"
            else:
                raise ResourceError(f"unsupported level directive {op!r}")
        except ValueError as exc:
            raise ResourceError(f"LEV line {line_no}: {exc}") from exc
    if not rooms:
        raise ResourceError("no rooms in level")
    for name, room in rooms.items():
        neighbors = list(room.neighbors)
        for slot, neighbor in enumerate(neighbors):
            if neighbor is not None and neighbor not in rooms:
                message = f"{name}: link references absent room {neighbor}"
                if unresolved_links is None:
                    raise ResourceError(message)
                unresolved_links.append(f"{message}; slot {slot} left empty")
                neighbors[slot] = None
        if tuple(neighbors) != room.neighbors:
            rooms[name] = replace(room, neighbors=tuple(neighbors))
    return Level(tuple(rooms.values()), movies, timer, tuple(messages))


def parse_static_vrx(data: bytes) -> Mesh:
    """Read the single-clump room subset; preserve plane records for later use."""
    vertices = []
    faces = []
    planes = []
    camera = None
    surface = Surface()
    collide = True
    in_clump = False
    ended = False

    for line_no, line in enumerate(_text(data).splitlines(), 1):
        fields = line.split()
        if not fields:
            continue
        op, *args = fields
        op = op.upper()
        try:
            if op.startswith("#"):
                if op == "##NOCOLLIDE" and not args:
                    collide = False
                elif op == "##COLLIDE" and not args:
                    collide = True
                if op == "##" and len(args) in (5, 6) and args[0].upper() == "CAMERA":
                    camera = _floats(args[1:])
                continue
            if ended:
                raise ResourceError("unexpected text after ModelEnd")
            if op == "CLUMPBEGIN" and not args and not in_clump and not vertices:
                in_clump = True
                continue
            if op == "CLUMPEND" and not args and in_clump:
                in_clump = False
                continue
            if op == "MODELEND" and not args and not in_clump:
                ended = True
                continue
            if not in_clump:
                raise ResourceError(f"{op!r} outside room clump")

            if op == "VERTEX" and len(args) == 6 and args[3].upper() == "UV":
                if len(vertices) >= MAX_CLUMP_VERTICES:
                    raise ResourceError("too many room vertices")
                vertices.append(Vertex(_floats(args[:3]), _floats(args[4:])))
            elif op == "TRIANGLE" and len(args) == 4:
                indices = tuple(int(index) - 1 for index in args[:3])
                if not all(0 <= index < len(vertices) for index in indices):
                    raise ResourceError("triangle has an out-of-range vertex index")
                next_face = int(args[3])
                if next_face < 0:
                    raise ResourceError("negative coplanar face reference")
                faces.append(Face(indices, next_face, surface, collide))
            elif op == "PLANE" and (len(args) == 10 or
                                     (len(args) == 11 and args[-1].lower() == "root")):
                planes.append(Plane(
                    _floats(args[:3]), _floats(args[3:6]),
                    tuple(int(item) for item in args[6:8]),
                    tuple(int(item) for item in args[8:10]), len(args) == 11,
                ))
            elif op == "TEXTURE" and len(args) == 1:
                # A pair of non-name tokens occurs in the sky room. Preserve
                # them for diagnostics; the preview uses a flat color fallback.
                surface = replace(surface, texture=args[0].upper())
            elif op == "COLOR" and len(args) == 3:
                surface = replace(surface, color=_floats(args))
            elif op in {"AMBIENT", "DIFFUSE", "OPACITY", "SPECULAR"} and len(args) == 1:
                surface = replace(surface, **{op.lower(): _floats(args)[0]})
            elif op == "TOGGLEREFRACTION" and not args:
                surface = replace(surface, refraction=not surface.refraction)
            else:
                raise ResourceError(f"unsupported static room directive {op!r}")
        except ValueError as exc:
            raise ResourceError(f"VRX line {line_no}: {exc}") from exc

    if not ended or not vertices or not faces:
        raise ResourceError("incomplete static room model")
    return Mesh(tuple(vertices), tuple(faces), tuple(planes), camera)


def parse_palette(data: bytes) -> bytes:
    """Return 256 sequential RGB triplets."""
    rows = _text(data).splitlines()
    if not rows or rows[0].upper().split() != ["PAL", "256"] or len(rows) != 257:
        raise ResourceError("expected exactly 256 palette entries")
    try:
        values = [row.split() for row in rows[1:]]
        if any(len(rgb) != 3 for rgb in values):
            raise ValueError("RGB triplets expected")
        return bytes(int(channel) for rgb in values for channel in rgb)
    except ValueError as exc:
        raise ResourceError(f"invalid palette color: {exc}") from exc


def parse_txl(data: bytes, palette: bytes) -> dict[str, Texture]:
    """Read the indexed mip chains in LEVEL001.TXL and expand the base images."""
    if len(palette) != 768:
        raise ResourceError("expected 256 RGB palette colors")
    table = [palette[i:i + 3] + b"\xff" for i in range(0, len(palette), 3)]
    textures = {}
    position = 0
    while position < len(data):
        if len(textures) >= MAX_TEXTURES or len(data) - position < 12:
            raise ResourceError("TXL table limit or truncated texture header")
        name = _asset_name(data[position:position + 8].partition(b"\0")[0].decode("latin-1"))
        if name in textures:
            raise ResourceError(f"duplicate TXL texture {name}")
        lod, = struct.unpack_from("<I", data, position + 8)
        if lod > MAX_TEXTURE_LOD:
            raise ResourceError(f"{name}: excessive TXL level of detail")
        size = 1 << lod
        start = position + 12
        position = start + ((1 << (2 * (lod + 1))) - 1) // 3
        if position > len(data):
            raise ResourceError(f"{name}: truncated TXL texture data")
        rgba = b"".join(table[value] for value in data[start:start + size * size])
        textures[name] = Texture(size, size, rgba)
    if not textures:
        raise ResourceError("empty TXL")
    return textures


def parse_3df(data: bytes, *, indexed_palette: bytes | None = None) -> Texture:
    """Read 3DF i8/argb1555 power-of-two mips, expanding the largest image."""
    fields = data.split(b"\n", 4)
    if len(fields) != 5 or fields[0].strip().lower() != b"3df v1.1":
        raise ResourceError("expected a 3df v1.1 header")
    fmt = fields[1].strip().lower()
    lod = re.fullmatch(rb"lod range:\s+(\d{1,4})\s+(\d{1,4})", fields[2].strip().lower())
    aspect = re.fullmatch(rb"aspect ratio:\s+([1248])\s+([1248])", fields[3].strip().lower())
    if fmt not in (b"i8", b"argb1555") or not lod or not aspect:
        raise ResourceError("unsupported 3df header fields")
    smallest, largest = map(int, lod.groups())
    ax, ay = map(int, aspect.groups())
    if (not 1 <= smallest <= largest <= (1 << MAX_TEXTURE_LOD)
            or smallest & (smallest - 1) or largest & (largest - 1)
            or min(ax, ay) != 1):
        raise ResourceError("invalid 3df dimensions")

    def dimensions(size):
        return max(1, size * ax // max(ax, ay)), max(1, size * ay // max(ax, ay))

    pixel_count = 0
    width, height = dimensions(largest)
    size = largest
    while size >= smallest:
        w, h = dimensions(size)
        pixel_count += w * h
        size //= 2
    payload = fields[4]
    stride = 1 if fmt == b"i8" else 2
    if len(payload) != pixel_count * stride:
        raise ResourceError("3df mip data size disagrees with header")

    if fmt == b"i8":
        if indexed_palette is None:
            table = [bytes((n, n, n, 255)) for n in range(256)]
        elif len(indexed_palette) == 768:
            table = [indexed_palette[i:i + 3] + b"\xff" for i in range(0, 768, 3)]
        else:
            raise ResourceError("expected 256 RGB palette colors")
        rgba = b"".join(table[v] for v in payload[:width * height])
    else:
        rgba = bytearray()
        for value, in struct.iter_unpack(">H", payload[:width * height * 2]):
            for shift in (10, 5, 0):
                channel = (value >> shift) & 31
                rgba.append((channel << 3) | (channel >> 2))
            rgba.append(255 if value & 0x8000 else 0)
    return Texture(width, height, bytes(rgba))


@dataclass(frozen=True)
class Portal:
    direction: str
    corners: tuple[tuple[float, float, float], ...]


def parse_world_portals(data: bytes) -> tuple[Portal, ...]:
    """Read the room portal rectangles observed in both Temple layouts."""
    declared_world = False
    direction = None
    corners = []
    portals = []
    for line_no, line in enumerate(_text(data).splitlines(), 1):
        fields = line.partition("#")[0].split()
        if not fields:
            continue
        op, *args = fields
        op = op.upper()
        try:
            if not declared_world and op == "WORLD_COORDS" and [arg.upper() for arg in args] == ["TRUE"]:
                declared_world = True
            elif (declared_world and direction is None and args == ["{"] and
                  op in {"NORTH", "SOUTH", "EAST", "WEST", "UP", "DOWN"}):
                direction = op
                corners = []
            elif direction is not None and op == "?" and len(args) == 3 and len(corners) < 4:
                corners.append(_floats(args))
            elif direction is not None and op == "}" and not args and len(corners) == 4:
                portals.append(Portal(direction, tuple(corners)))
                direction = None
            else:
                raise ResourceError(f"unsupported or out-of-order portal directive {op!r}")
        except ValueError as exc:
            raise ResourceError(f"POR line {line_no}: {exc}") from exc
    if not declared_world or direction is not None:
        raise ResourceError("incomplete world-space portal definition")
    return tuple(portals)


def room_bsp(mesh: Mesh) -> tuple[int, tuple[tuple[int, ...], ...]]:
    """Validate the BSP and return its 1-based root and per-plane face indexes."""
    roots = [i for i, plane in enumerate(mesh.planes, 1) if plane.root]
    if len(roots) != 1:
        raise ResourceError("expected one room BSP root")
    todo = roots[:]
    visited = set()
    assigned = set()
    lists = [None] * len(mesh.planes)
    while todo:
        index = todo.pop()
        if not 1 <= index <= len(mesh.planes) or index in visited:
            raise ResourceError("out-of-range, duplicate or cyclic BSP plane")
        visited.add(index)
        plane = mesh.planes[index - 1]
        todo.extend(child for child in plane.children if child)
        faces = []
        for face in plane.face_heads:
            while face:
                if not 1 <= face <= len(mesh.faces) or face in assigned:
                    raise ResourceError("out-of-range, duplicate or cyclic BSP face")
                assigned.add(face)
                faces.append(face - 1)
                face = mesh.faces[face - 1].next_coplanar_face
        lists[index - 1] = tuple(faces)
    if len(visited) != len(mesh.planes) or len(assigned) != len(mesh.faces):
        raise ResourceError("BSP has disconnected planes or faces")
    return roots[0], tuple(lists)
