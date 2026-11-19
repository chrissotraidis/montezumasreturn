#!/usr/bin/env python3
"""Check initial scared-controller attachments against native census matrices.

This compares constructor rest frames, not moving AI animation phases.
The native path-model basis is transposed to the portable column convention.
"""
import argparse
import csv
import json
import math
from pathlib import Path
import struct


def compose(a, b):
    r, t = a
    s, u = b
    return ([sum(r[3*i+k]*s[3*k+j] for k in range(3)) for i in range(3) for j in range(3)],
            [sum(r[3*i+k]*u[k] for k in range(3))+t[i] for i in range(3)])


def placement(pos, angles, scale=(1, 1, 1)):
    x, y, z = angles
    cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    r, _ = compose(([cy, 0, sy, 0, 1, 0, -sy, 0, cy], [0]*3),
                   ([1, 0, 0, 0, cx, -sx, 0, sx, cx], [0]*3))
    r, _ = compose((r, [0]*3), ([cz, -sz, 0, sz, cz, 0, 0, 0, 1], [0]*3))
    return [v*scale[j % 3] for j, v in enumerate(r)], list(pos)


def check(native, assets, tolerance=1e-4):
    objects = (assets/"objects.bin").read_bytes()
    events = (assets/"events.bin").read_bytes()
    actors = (assets/"actors.bin").read_bytes()
    if objects[:8] not in (b"MR64OB05",b"MR64OB06") or actors[:8] not in (b"MR64AC03",b"MR64AC04",b"MR64AC05",b"MR64AC06") or events[:8] not in (b"MR64EV01",b"MR64EV02",b"MR64EV03"):
        raise ValueError("unsupported attachment reference format")
    actor_stride=124 if actors[:8] in (b"MR64AC04",b"MR64AC05",b"MR64AC06") else 92
    event_stride={b"MR64EV01":72,b"MR64EV02":76,b"MR64EV03":80}[events[:8]]
    models, count = struct.unpack_from(">HH", objects, 8)
    with native.open() as source:
        rows = list(csv.DictReader(source))
    first = min(int(r["tick"]) for r in rows)
    rows = [r for r in rows if int(r["tick"]) == first and r["vtable"] == "004a78d0"]

    def instance(i):
        at = 16+24*models+288*i
        model, room, flags = struct.unpack_from(">hhI", objects, at)
        p, r, s = (struct.unpack_from(">3f", objects, at+k) for k in (8, 20, 32))
        intrinsic = struct.unpack_from(">12f", objects, at+240)
        return model, room, flags, placement(p, r, s), (intrinsic[:9], intrinsic[9:])

    def nodes(model, root):
        at = 16+24*model
        number, _, start = struct.unpack_from(">HHI", objects, at+8)
        result = []
        for n in range(number):
            parent = struct.unpack_from(">h", objects, start+64*n)[0]
            values = struct.unpack_from(">12f", objects, start+64*n+8)
            result.append(compose(result[parent] if parent >= 0 else root, (values[:9], values[9:])))
        return result

    targets = {}
    for i in range(struct.unpack_from(">H", actors, 8)[0]):
        at = 16+actor_stride*i
        if not actors[at+21] & 4:
            continue
        event = struct.unpack_from(">h", actors, at+16)[0]
        body = struct.unpack_from(">h", events, 16+event_stride*event+10)[0]
        targets[body] = actors[at:at+16].split(b"\0")[0].decode()
    checks = []
    for i in range(count):
        model, _, flags, local, _ = instance(i)
        parent, node = (flags >> 16)-1, (flags >> 2 & 63)-1
        if parent not in targets or node < 0:
            continue
        # Invisible attachment frames have no native model to compare.
        number, _, start = struct.unpack_from(">HHI", objects, 16+24*model+8)
        if not any(struct.unpack_from(">H", objects, start+64*n+2)[0] for n in range(number)):
            continue
        parent_model, _, _, frame, skin = instance(parent)
        bone = nodes(parent_model, compose(frame, skin))[node]
        expected_r, expected_t = compose(bone, local)
        row = min(rows, key=lambda r: sum((float(r[k])-v)**2 for k, v in zip(("x", "y", "z"), expected_t)))
        actual_t = [float(row[k]) for k in ("x", "y", "z")]
        actual_r = [float(row[f"m{j}{k}"]) for k in range(3) for j in range(3)]
        position_error = math.dist(expected_t, actual_t)
        basis_error = max(abs(a-b) for a, b in zip(expected_r, actual_r))
        checks.append(dict(controller=targets[parent], body=i, position_error=position_error,
                           basis_error=basis_error, passed=position_error <= tolerance and basis_error <= tolerance))
    covered = {c["controller"] for c in checks}
    return dict(passed=bool(checks) and covered == set(targets.values()) and all(c["passed"] for c in checks),
                initial_rest_frame_only=True, tolerance=tolerance, checks=checks)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("native", type=Path)
    parser.add_argument("assets", type=Path)
    args = parser.parse_args()
    result = check(args.native, args.assets)
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["passed"] else 1)
