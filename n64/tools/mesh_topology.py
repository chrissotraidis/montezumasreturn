"""Conform triangle boundaries to existing mesh vertices before quantization.

Records are (three positions, three attribute tuples, opaque payload). Only
existing positions are inserted; attributes interpolate on the parent edge.
"""
from bisect import bisect_left, bisect_right
import math


def conform_triangles(triangles, scale):
    if not math.isfinite(scale) or scale <= 0:
        raise ValueError('mesh scale must be finite and positive')
    # Deduplicate positions that the GPU cannot distinguish. Sorting makes the
    # representative independent of texture/batch ordering.
    positions = sorted({tuple(p) for points, _, _ in triangles for p in points})
    canonical = {}
    for p in positions:
        if len(p) != 3 or not all(math.isfinite(v) for v in p):
            raise ValueError('invalid mesh position')
        canonical.setdefault(tuple(round(v * scale) for v in p), p)
    positions = list(canonical.values())
    axes = [sorted((p[k], p) for p in positions) for k in range(3)]
    coordinates = [[v for v, _ in axis] for axis in axes]
    edge_cache = {}

    def key(p):
        return tuple(round(v * scale) for v in p)

    def edge_points(a, b):
        if (a, b) in edge_cache:
            return edge_cache[a, b]
        delta = tuple(y - x for x, y in zip(a, b))
        length2 = sum(x * x for x in delta)
        if not length2:
            return []
        # VRX positions originate as single precision, with decimal text
        # rounding as well. This tolerance handles that precision, rather than
        # snapping arbitrary nearby geometry to the packed grid.
        tolerance = 2e-6 + math.ldexp(max(1., *map(abs, a), *map(abs, b)), -22)
        axis = max(range(3), key=lambda k: abs(delta[k]))
        lo, hi = sorted((a[axis], b[axis]))
        first = bisect_left(coordinates[axis], lo - tolerance)
        last = bisect_right(coordinates[axis], hi + tolerance)
        endpoints = {key(a), key(b)}
        selected = []
        for _, p in axes[axis][first:last]:
            if key(p) in endpoints:
                continue
            t = sum((p[k] - a[k]) * delta[k] for k in range(3)) / length2
            if not 0 < t < 1:
                continue
            error2 = sum((p[k] - a[k] - t * delta[k]) ** 2 for k in range(3))
            if error2 <= tolerance * tolerance:
                selected.append((t, p))
        selected.sort()
        edge_cache[a, b] = selected
        edge_cache[b, a] = [(1 - t, p) for t, p in reversed(selected)]
        return selected

    def normal(points):
        a, b, c = points
        u = [b[k] - a[k] for k in range(3)]
        v = [c[k] - a[k] for k in range(3)]
        return tuple(u[(k + 1) % 3] * v[(k + 2) % 3] -
                     u[(k + 2) % 3] * v[(k + 1) % 3] for k in range(3))

    output = []
    for points, values, payload in triangles:
        points = tuple(map(tuple, points))
        values = tuple(map(tuple, values))
        if len(points) != 3 or len(values) != 3 or len({len(v) for v in values}) != 1:
            raise ValueError('invalid triangle attributes')
        parent_normal = normal(points)
        if not any(parent_normal):
            output.append((points, values, payload))
            continue
        pieces = [(points, values)]
        for edge in range(3):
            a, b = points[edge], points[(edge + 1) % 3]
            av, bv = values[edge], values[(edge + 1) % 3]
            start = a
            for t, point in edge_points(a, b):
                interpolated = tuple(x + t * (y - x) for x, y in zip(av, bv))
                for index, (pp, vv) in enumerate(pieces):
                    found = next((k for k in range(3) if pp[k] == start and pp[(k + 1) % 3] == b), None)
                    if found is None:
                        continue
                    k = found
                    third = (k + 2) % 3
                    children = [((start, point, pp[third]), (vv[k], interpolated, vv[third])),
                                ((point, b, pp[third]), (interpolated, vv[(k + 1) % 3], vv[third]))]
                    if any(sum(x * y for x, y in zip(normal(cp), parent_normal)) <= 0
                           for cp, _ in children):
                        break
                    pieces[index:index + 1] = children
                    start = point
                    break
        output.extend((pp, vv, payload) for pp, vv in pieces)
    return output
