"""Read KIP animations from the retail game.

Text: `frames N`, `parts M`, then per part `index name`, `pos K` keys and
`rot K` keys. A position key is `frame : x y z, e1 e2` followed by one line
per axis with that axis's cubic `a b c d` over the interval to the next key
(t from 0 to 1). A rotation key is `frame : x y z w, e1 e2` followed by two
control quaternions for spherical-quadrangle interpolation to the next key.
The two trailing numbers are always zero in the retail files.
"""
from __future__ import annotations

from dataclasses import dataclass
import math

from .temple import ResourceError


@dataclass
class PosKey:
    frame: int
    cubic: tuple[tuple[float, float, float, float], ...]   # per axis a b c d


@dataclass
class RotKey:
    frame: int
    q: tuple[float, float, float, float]
    a: tuple[float, float, float, float]
    b: tuple[float, float, float, float]


@dataclass
class Track:
    name: str
    pos: list[PosKey]
    rot: list[RotKey]
    index: int = -1             # authored part index, excluding unnamed clumps


@dataclass
class Animation:
    frames: int
    tracks: list[Track]


def _numbers(line: str) -> list[float]:
    return [float(v) for v in line.replace(",", " ").replace(":", " ").split()]


def parse_kip(data: bytes) -> Animation:
    lines = [l for l in data.decode("latin-1").replace("\x1a", "").splitlines() if l.strip()]
    it = iter(lines)
    try:
        frames = int(next(it).split()[1])
        parts = int(next(it).split()[1])
        tracks = []
        for _ in range(parts):
            index, name = next(it).split(None, 1)
            kind, count = next(it).split()
            if kind.lower() != "pos":
                raise ResourceError("expected pos keys")
            pos = []
            for _ in range(int(count)):
                head = _numbers(next(it))
                axes = tuple(tuple(_numbers(next(it))[:4]) for _ in range(3))
                pos.append(PosKey(int(head[0]), axes))
            kind, count = next(it).split()
            if kind.lower() != "rot":
                raise ResourceError("expected rot keys")
            rot = []
            for _ in range(int(count)):
                head = _numbers(next(it))
                a = tuple(_numbers(next(it))[:4])
                b = tuple(_numbers(next(it))[:4])
                rot.append(RotKey(int(head[0]), tuple(head[1:5]), a, b))
            tracks.append(Track(name.strip().upper(), pos, rot, int(index)))
    except (StopIteration, ValueError, IndexError) as exc:
        raise ResourceError(f"bad KIP data: {exc}") from exc
    return Animation(frames, tracks)


def _slerp(p, q, t):
    d = sum(a * b for a, b in zip(p, q))
    # Authored spline controls preserve quaternion sign (native joint audit).
    if d > 0.9995:
        r = tuple(a + (b - a) * t for a, b in zip(p, q))
    else:
        th = math.acos(d)
        s = math.sin(th)
        r = tuple((math.sin((1 - t) * th) * a + math.sin(t * th) * b) / s for a, b in zip(p, q))
    n = math.sqrt(sum(v * v for v in r)) or 1.
    return tuple(v / n for v in r)


def sample(track: Track, frame: float):
    """Position and quaternion (x y z w) of a track at a frame."""
    def segment(keys):
        k = 0
        while k + 1 < len(keys) and keys[k + 1].frame <= frame:
            k += 1
        nxt = keys[k + 1] if k + 1 < len(keys) else None
        t = 0. if nxt is None or nxt.frame == keys[k].frame else \
            (frame - keys[k].frame) / (nxt.frame - keys[k].frame)
        return keys[k], nxt, min(max(t, 0.), 1.)
    key, _, t = segment(track.pos)
    pos = tuple(a + b * t + c * t * t + d * t * t * t for a, b, c, d in key.cubic)
    key, nxt, t = segment(track.rot)
    if nxt is None:
        quat = key.q
    else:
        quat = _slerp(_slerp(key.q, nxt.q, t), _slerp(key.a, key.b, t), 2 * t * (1 - t))
    return pos, quat
