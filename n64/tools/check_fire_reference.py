#!/usr/bin/env python3
"""Check native torch damage against converted box/rate and ten substeps.

Only recorded endpoints are available: player motion is linearly interpolated
within a tick and the actual native flame matrix is held for that tick.
One substep of error is allowed; this is not an AI trajectory comparison.
"""
import argparse
import csv
import json
import math
from pathlib import Path
import struct


def check(native, assets):
    events = (assets/"events.bin").read_bytes()
    bodies = (assets/"objects.bin").read_bytes()
    actors = (assets/"actors.bin").read_bytes()
    if events[:8] not in (b"MR64EV02",b"MR64EV03") or bodies[:8] not in (b"MR64OB05",b"MR64OB06") or actors[:8] not in (b"MR64AC03",b"MR64AC04",b"MR64AC05",b"MR64AC06"):
        raise ValueError("unsupported fire reference format")
    rooms = [r["room"] for r in json.loads((assets/"manifest.json").read_text())["rooms"]]
    models = struct.unpack_from(">H", bodies, 8)[0]
    event_stride=80 if events[:8]==b"MR64EV03" else 76
    definitions = []
    for i in range(struct.unpack_from(">H", events, 8)[0]):
        at = 16+event_stride*i
        if events[at+6] != 6 or not events[at+7] & 4:
            continue
        room, = struct.unpack_from(">h", events, at+4)
        instance, = struct.unpack_from(">h", events, at+10)
        body = 16+24*models+288*instance
        parent = (struct.unpack_from(">I", bodies, body+4)[0] >> 16)-1
        if parent < 0:
            raise ValueError("expected a flame-parented damage volume")
        parent_at = 16+24*models+288*parent
        scale = struct.unpack_from(">f", bodies, parent_at+32)[0]
        own = struct.unpack_from(">3f", bodies, body+32)
        if own != (1., 1., 1.):
            raise ValueError("native torch audit expects a unit-scale zone")
        box = struct.unpack_from(">6f", events, at+24)
        rate = struct.unpack_from(">f", events, at+event_stride-4)[0]
        definitions.append((rooms[room], box, rate, scale))
    if not definitions or any(d != definitions[0] for d in definitions):
        raise ValueError("expected one homogeneous torch-volume family")
    room, box, rate, visual_scale = definitions[0]
    actor_stride=124 if actors[:8] in (b"MR64AC04",b"MR64AC05",b"MR64AC06") else 92
    bites = [struct.unpack_from(">f", actors, 16+actor_stride*i+76)[0]
             for i in range(struct.unpack_from(">H", actors, 8)[0]) if actors[16+actor_stride*i+21] & 4]
    flames = {}
    with (native/"entities.csv").open() as source:
        for r in csv.DictReader(source):
            if r["home_room"] != room or not r.get("m00"):
                continue
            basis = [[float(r[f"m{i}{j}"]) for j in range(3)] for i in range(3)]
            scale = math.sqrt(sum(v*v for v in basis[0]))
            if abs(scale-visual_scale) <= 1e-5:
                flames.setdefault(int(r["tick"]), []).append(
                    ([float(r[k]) for k in ("x", "y", "z")], [[v/scale for v in row] for row in basis]))
    if not flames:
        raise ValueError("no native flame matrices (enable MONTE_ENTITY_MATRIX/anonymous room)")
    with (native/"campaign.csv").open() as source:
        rows = list(csv.DictReader(source))
    comparisons, direct = [], []
    fire_loss = quantum_error = 0.
    for previous, current in zip(rows, rows[1:]):
        loss = float(previous["health"])-float(current["health"])
        dt = float(current["sim_dt"])
        if loss > rate*dt+2e-6:
            direct.append(dict(tick=int(current["tick"]), health_loss=loss,
                               matches_authored_hit=any(abs(loss-v) <= 2e-6 for v in bites)))
            continue
        observed = round(max(0., loss)/(rate*dt)*10)
        if loss > 1e-6:
            fire_loss += loss
            quantum_error = max(quantum_error, abs(loss-observed*rate*dt/10))
        p0 = [float(previous[k]) for k in ("player_x", "player_y", "player_z")]
        p1 = [float(current[k]) for k in ("player_x", "player_y", "player_z")]
        predicted = 0
        for substep in range(1, 11):
            point = [a+(b-a)*substep/10 for a, b in zip(p0, p1)]
            for center, inverse_rotation in flames.get(int(current["tick"]), []):
                delta = [a-b for a, b in zip(point, center)]
                local = [sum(a*b for a, b in zip(axis, delta)) for axis in inverse_rotation]
                if all(min(box[k], box[k+3])-1e-5 <= local[k] <= max(box[k], box[k+3])+1e-5 for k in range(3)):
                    predicted += 1
        if predicted or observed:
            comparisons.append(dict(tick=int(current["tick"]), observed=observed, predicted=predicted,
                                    error=abs(predicted-observed)))
    return dict(passed=fire_loss > 0 and len(comparisons) >= 6 and quantum_error <= 2e-6
                and all(r["error"] <= 1 for r in comparisons) and all(r["matches_authored_hit"] for r in direct),
                native_key_only=True, endpoint_interpolation_only=True, substeps=10,
                damage_rate=rate, fire_health_loss=fire_loss, quantum_max_error=quantum_error,
                compared_ticks=len(comparisons), exact_ticks=sum(r["error"] == 0 for r in comparisons),
                within_one_substep=sum(r["error"] <= 1 for r in comparisons), direct_hits=direct,
                rows=comparisons)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("native", type=Path)
    parser.add_argument("assets", type=Path)
    args = parser.parse_args()
    result = check(args.native, args.assets)
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["passed"] else 1)
