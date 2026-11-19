"""Read object models (VRX files with ObjectBegin parts) from the retail game.

A model is a set of named parts, each with its own vertices (1-based
triangle indices), surface settings and BSP planes, and a clump hierarchy
that places parts with 3x3 + translation transforms relative to their
parent. `##NOCOLLIDE` / `##COLLIDE` switch collision for subsequent faces,
including changes within one part. Directives are case-insensitive.
"""
from __future__ import annotations

from dataclasses import dataclass, field, replace

from .temple import Face, Plane, ResourceError, Surface, Vertex, _floats, _text


@dataclass
class Part:
    name: str
    center: tuple[float, float, float]
    radius: float
    collide: bool
    vertices: list[Vertex] = field(default_factory=list)
    faces: list[Face] = field(default_factory=list)
    planes: list[Plane] = field(default_factory=list)


@dataclass
class Node:
    part: str | None
    parent: int                     # -1 for the root
    rotation: tuple[float, ...]     # row-major 3x3
    translation: tuple[float, float, float]


@dataclass
class Model:
    parts: dict[str, Part]
    nodes: list[Node]


IDENTITY = (1., 0., 0., 0., 1., 0., 0., 0., 1.)


def parse_model(data: bytes) -> Model:
    parts: dict[str, Part] = {}
    nodes: list[Node] = []
    part: Part | None = None
    surface = Surface()
    collide = True
    stack: list[int] = []
    pending = (IDENTITY, (0., 0., 0.))
    numbers: list[str] | None = None   # a Transform that continues on later lines
    for line_no, line in enumerate(_text(data).splitlines(), 1):
        fields = line.split()
        if not fields:
            continue
        if numbers is not None:
            numbers += fields
            if len(numbers) >= 12:
                values = _floats(numbers[:12])
                pending = (values[:9], values[9:12])
                numbers = None
            continue
        op, *args = fields
        up = op.upper()
        try:
            if up == "##NOCOLLIDE":
                collide = False
            elif up == "##COLLIDE":
                collide = True
            elif op.startswith("#"):
                continue
            elif up == "OBJECTBEGIN":
                center = _floats(args[1:4]) if len(args) >= 4 else (0., 0., 0.)
                radius = _floats(args[4:5])[0] if len(args) >= 5 else 0.
                part = Part(args[0].upper(), center, radius, collide)
                parts[part.name] = part
                surface = Surface()
            elif up == "OBJECTEND":
                part = None
            elif up == "VERTEX" and part is not None and len(args) >= 6 and args[3].upper() == "UV":
                part.vertices.append(Vertex(_floats(args[:3]), _floats(args[4:6])))
            elif up == "TRIANGLE" and part is not None and len(args) >= 3:
                idx = tuple(int(i) - 1 for i in args[:3])
                if not all(0 <= i < len(part.vertices) for i in idx):
                    raise ResourceError("triangle has an out-of-range vertex index")
                part.faces.append(Face(idx, int(args[3]) if len(args) > 3 else 0, surface, collide))
            elif up == "PLANE" and part is not None and len(args) >= 10:
                part.planes.append(Plane(_floats(args[:3]), _floats(args[3:6]),
                                         tuple(int(a) for a in args[6:8]),
                                         tuple(int(a) for a in args[8:10]),
                                         len(args) > 10 and args[10].lower() == "root"))
            elif up == "TEXTURE" and args:
                name = args[0].upper()
                surface = replace(surface, texture=None if name == "NULL" else name)
            elif up == "COLOR" and len(args) == 3:
                surface = replace(surface, color=_floats(args))
            elif up in {"AMBIENT", "DIFFUSE", "OPACITY", "SPECULAR"} and args:
                surface = replace(surface, **{up.lower(): _floats(args[:1])[0]})
            elif up == "TOGGLEREFRACTION":
                surface = replace(surface, refraction=not surface.refraction)
            elif up == "LIGHTSAMPLING":
                continue
            elif up == "TRANSFORM":
                if len(args) >= 12:
                    values = _floats(args[:12])
                    pending = (values[:9], values[9:12])
                else:
                    numbers = list(args)
            elif up in {"TRANSFORMBEGIN", "TRANSFORMEND"}:
                if up == "TRANSFORMEND":
                    pending = (IDENTITY, (0., 0., 0.))
            elif up == "CLUMPBEGIN":
                nodes.append(Node(None, stack[-1] if stack else -1, *pending))
                stack.append(len(nodes) - 1)
                pending = (IDENTITY, (0., 0., 0.))
            elif up == "CLUMPEND":
                if stack:
                    stack.pop()
            elif up == "OBJECT" and args and stack:
                nodes[stack[-1]].part = args[0].upper()
            elif up == "MODELEND":
                break
            else:
                raise ResourceError(f"unsupported model directive {op!r}")
        except ValueError as exc:
            raise ResourceError(f"model line {line_no}: {exc}") from exc
    for part in parts.values():
        if part.faces:
            part.collide = any(face.collide for face in part.faces)
    for node in nodes:
        if node.part is not None and node.part not in parts:
            raise ResourceError(f"clump references absent part {node.part}")
    return Model(parts, nodes)
