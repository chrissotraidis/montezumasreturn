"""Read the retail object scripts: RAT room files and OAT object types.

Both use lines of `KEY values...`, blocks `KEY {` ... `}` and list items
`? values` or `? {` ... `}`. `#` starts a comment. Keys are
case-insensitive; `a:b` keys override field `b` inside block `a`.
"""
from __future__ import annotations

import copy
from dataclasses import dataclass, field


@dataclass
class Node:
    key: str                      # lower case; "?" for list items
    args: list[str] = field(default_factory=list)
    children: list["Node"] | None = None   # None for plain lines
    patch: bool = False           # made by an `a:b` override: merges into the inherited block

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

    def oat_tree(self, name: str) -> Node:
        """An OAT file as a merged tree (its own BASEFILE chain applied)."""
        name = name.upper()
        cache = self.__dict__.setdefault("trees", {})
        if name in cache:
            return cache[name]
        cache[name] = Node("root", [], [])
        for archive in self.archives:
            try:
                text = archive.read(name + ".OAT").decode("latin-1")
            except KeyError:
                continue
            cache[name] = merge_tree(self, parse(text))
            break
        return cache[name]

    def resolve(self, node: Node) -> dict[str, list[str]]:
        node = object_attributes(node)
        merged: dict[str, list[str]] = {}
        for child in node.children or ():
            if child.key == "basefile" and child.args:
                merged.update(self.oat(child.args[0]))
        merged.update(flatten(node))
        merged.pop("basefile", None)
        return merged


def objects(rat: Node, library: Library | None = None) -> list[Node]:
    """Expand room-level BASEFILE placement lists in their authored order."""
    def expand(block, ancestry):
        for item in block.children or ():
            if item.key != "basefile":
                if item.children:
                    yield item
                continue
            if len(item.args) != 1 or library is None:
                raise ValueError("room object list BASEFILE needs an archive and one name")
            name = item.args[0].upper()
            if name in ancestry:
                raise ValueError(f"recursive room object list {name}")
            for archive in library.archives:
                try:
                    data = archive.read(name + ".OAT")
                except KeyError:
                    continue
                included = parse(data.decode("latin-1"))
                yield from expand(included.find("objects") or included, (*ancestry, name))
                break
            else:
                raise ValueError(f"missing room object list {name}")
    block = rat.find("objects")
    return list(expand(block, ())) if block else []


def object_attributes(node: Node) -> Node:
    """Legacy placement + OBJATTRIBS wrapper, before BASEFILE resolution.

    Keep placement on the object and attributes at the same semantic root.
    Copies preserve cached OATs and the caller's parsed source tree.
    """
    blocks = node.all("objattribs")
    if not blocks:
        return node
    if (len(blocks) != 1 or blocks[0].children is None or blocks[0].args
            or any(c.key not in ("objstr", "objattribs") for c in node.children or ())
            or len(node.all("objstr")) > 1):
        raise ValueError("unsupported OBJATTRIBS object wrapper")
    children = copy.deepcopy(blocks[0].children)
    placement = node.find("objstr")
    if placement:
        children = [c for c in children if c.key != "objstr"]
        children.append(copy.deepcopy(placement))
    return Node(node.key, list(node.args), children, node.patch)


def _patch(tree: Node, path: list[str], node: Node) -> None:
    """Apply an `a:b:c` override inside tree."""
    target = tree
    for key in path[:-1]:
        found = target.find(key)
        if found is None or found.children is None:
            found = Node(key, [], [], patch=True)
            target.children.append(found)
        target = found
    leaf = Node(path[-1], node.args, node.children, node.patch)
    for i, child in enumerate(target.children):
        if child.key == leaf.key:
            if leaf.patch and child.children is not None:
                for sub in leaf.children:
                    if sub.key == "?":
                        child.children.append(sub)
                    else:
                        _patch(child, [sub.key], sub)
                return
            target.children[i] = leaf
            return
    target.children.append(leaf)


def merge_tree(library: "Library", node: Node) -> Node:
    """The object's tree with BASEFILE parents applied first. The object's
    own lines and blocks replace inherited ones with the same key; `a:b`
    keys patch inside blocks."""
    node = object_attributes(node)
    merged = Node(node.key, node.args, [])
    for child in node.children or ():
        if child.key == "basefile" and child.args:
            base = library.oat_tree(child.args[0])
            for inherited in base.children or ():
                # Copies: patches below must not change the cached base tree.
                _patch(merged, [inherited.key], copy.deepcopy(inherited))
    for child in node.children or ():
        if child.key == "basefile":
            continue
        if child.key == "?":
            merged.children.append(child)
        else:
            _patch(merged, child.key.split(":"), child)
    return merged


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
