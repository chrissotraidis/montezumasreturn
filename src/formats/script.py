"""Read the retail object scripts: RAT room files and OAT object types.

Both use lines of `KEY values...`, blocks `KEY {` ... `}` and list items
`? values` or `? {` ... `}`. `#` starts a comment. Keys are
case-insensitive; `a:b` keys override field `b` inside block `a`.
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Node:
    key: str                      # lower case; "?" for list items
    args: list[str] = field(default_factory=list)
    children: list["Node"] | None = None   # None for plain lines

    def find(self, key: str) -> "Node | None":
        for child in self.children or ():
            if child.key == key:
                return child
        return None

    def all(self, key: str) -> list["Node"]:
        return [c for c in self.children or () if c.key == key]


def parse(text: str) -> Node:
    root = Node("root", children=[])
    stack = [root]
    for raw in text.replace("\x1a", "").splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        tokens = line.replace("(", " ( ").replace(")", " ) ").split()
        if tokens == ["}"]:
            if len(stack) > 1:
                stack.pop()
            continue
        opens = tokens[-1] == "{"
        if opens:
            tokens = tokens[:-1]
        if not tokens:            # a bare "{" continues the previous key
            if stack[-1].children and stack[-1].children[-1].children is None:
                stack[-1].children[-1].children = []
                stack.append(stack[-1].children[-1])
            continue
        node = Node(tokens[0].lower(), tokens[1:], [] if opens else None)
        stack[-1].children.append(node)
        if opens:
            stack.append(node)
    return root


def flatten(node: Node, prefix: str = "", out: dict | None = None) -> dict[str, list[str]]:
    """Map "path:key" to the last value given for it; list items keep order."""
    out = {} if out is None else out
    for child in node.children or ():
        if child.key == "?":
            continue
        path = prefix + child.key
        if child.children is not None:
            flatten(child, path + ":", out)
            out.setdefault(path, [])
        else:
            out[path] = child.args
    return out


class Library:
    """Resolves BASEFILE inheritance against the level and main archives."""

    def __init__(self, *archives):
        self.archives = archives
        self.cache: dict[str, dict] = {}

    def oat(self, name: str) -> dict[str, list[str]]:
        name = name.upper()
        if name in self.cache:
            return self.cache[name]
        self.cache[name] = {}
        for archive in self.archives:
            try:
                text = archive.read(name + ".OAT").decode("latin-1")
            except KeyError:
                continue
            self.cache[name] = self.resolve(parse(text))
            break
        return self.cache[name]

    def resolve(self, node: Node) -> dict[str, list[str]]:
        merged: dict[str, list[str]] = {}
        for child in node.children or ():
            if child.key == "basefile" and child.args:
                merged.update(self.oat(child.args[0]))
        merged.update(flatten(node))
        merged.pop("basefile", None)
        return merged


def objects(rat: Node) -> list[Node]:
    block = rat.find("objects")
    return [item for item in (block.children if block else []) if item.key == "?" and item.children]


def object_frame(obj: Node) -> tuple[tuple[float, ...], tuple[float, ...], tuple[float, ...]]:
    """Position, rotation (radians) and scale from an OBJSTR line."""
    line = obj.find("objstr")
    values = [float(v) for v in line.args[1:]] if line else []
    values += [0.0] * (15 - len(values))
    return tuple(values[0:3]), tuple(values[6:9]), tuple(values[12:15]) if len(values) >= 15 else (1., 1., 1.)


def zone_box(values: list[str]) -> tuple[float, ...] | None:
    """`ZONE zone box ( x1 y1 z1 x2 y2 z2 )` arguments -> six floats, else None."""
    if values and values[0].lower() == "zone":
        values = values[1:]
    if len(values) >= 9 and values[0].lower() == "box" and values[1] == "(":
        return tuple(float(v) for v in values[2:8])
    return None
