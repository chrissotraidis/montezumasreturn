#!/usr/bin/env python3
"""Score the N64 physics on short segments that each start from the
reference state, using the host simulator (scripts/n64/sim.sh builds it).

Each segment starts before tick s with the reference position, velocity,
yaw and yaw rate, replays the recorded input for N ticks, and reports the
largest position and yaw error. Prints a JSON summary.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path
import struct
import subprocess

ROOT = Path(__file__).resolve().parents[2]


def replay(path: Path) -> list[tuple[float, int]]:
    data = path.read_bytes()
    count, = struct.unpack_from(">I", data, 8)
    return [struct.unpack_from(">fH", data, 12 + 6 * i) for i in range(count)]


def wrap(a: float) -> float:
    return (a + math.pi) % (2 * math.pi) - math.pi


def camera_file(reference: Path) -> Path:
    """Write the reference's camera rows (tick x y z yaw pitch) for MR64_CAMERA.

    The host simulator steps bodies before a segment in the rooms seen from
    them, as the original only updates objects in rooms it draws."""
    out = ROOT / "build/n64" / f"camera-{reference.parent.name}-{reference.stem}.txt"
    seen = set()
    with reference.open(newline="") as f, out.open("w") as o:
        for row in csv.DictReader(f):
            if row["tick"] in seen:
                break
            seen.add(row["tick"])
            o.write(" ".join(row[k] for k in ("tick", "camera_x", "camera_y", "camera_z", "yaw", "pitch")) + "\n")
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--reference", type=Path,
                        default=ROOT / "build/n64/ref/t1-replay-1/t1/trace.csv")
    parser.add_argument("--level", type=Path, default=ROOT / "build/n64/fs/t1/level.bin")
    parser.add_argument("--replay", type=Path, default=ROOT / "build/n64/fs/t1/t1rec.bin")
    parser.add_argument("--length", type=int, default=40, help="ticks per segment")
    parser.add_argument("--step", type=int, default=40, help="ticks between segment starts")
    parser.add_argument("--tolerance", type=float, default=0.25)
    parser.add_argument("--yaw-tolerance", type=float, default=0.1)
    parser.add_argument("--velocity-tolerance", type=float, default=1.0)
    parser.add_argument("--detail", type=Path, help="write per-segment results here")
    parser.add_argument("--starts", type=int, nargs="*", help="score only these start ticks")
    parser.add_argument("--write-bin", type=Path,
                        help="write the segment start states for the n3_replay ROM and exit")
    parser.add_argument("--n64-log", type=Path,
                        help="score MR64S lines from an ares run instead of the host simulator")
    args = parser.parse_args()
    ticks = replay(args.replay)
    n64_lines = args.n64_log.read_text(errors="replace").splitlines() if args.n64_log else []
    ref = {}
    with args.reference.open(newline="") as f:
        for row in csv.DictReader(f):
            t = int(row["tick"])
            if t in ref:
                break
            ref[t] = (float(row["player_x"]), float(row["player_y"]), float(row["player_z"]),
                      float(row["yaw"]))
    sim = ROOT / "build/n64/sim"
    results = []
    # Room changes of the reference, for body clocks (the host simulator
    # steps bodies through the level time before each segment).
    import os
    level_data = args.level.read_bytes()
    nrooms, ntex = struct.unpack_from(">HH", level_data, 8)
    rooms = []
    for i in range(nrooms):
        rec = struct.unpack_from(">8s3f6h3f3f", level_data, 12 + 12 * ntex + 108 * i)
        rooms.append((rec[0].rstrip(b"\0").decode(), rec[10:13], rec[13:16], rec[4:10]))
    def inside(r, p):
        return all(r[1][k] <= p[k] <= r[2][k] for k in range(3))
    schedule, current = [], None
    for t in sorted(ref):
        p = ref[t][:3]
        if current is not None and inside(rooms[current], p):
            continue
        found = next((l for l in (rooms[current][3] if current is not None else []) if l >= 0 and inside(rooms[l], p)), None)
        if found is None:
            found = next((i for i, r in enumerate(rooms) if inside(r, p) and r[2][0] - r[1][0] < 1000), current)
        if found != current and found is not None:
            schedule.append(f"{t}:{rooms[found][0]}")
            current = found
    env = dict(os.environ, MR64_CAMERA=str(camera_file(args.reference)))
    starts = args.starts or range(3, len(ticks) - args.length, args.step)
    states = []
    for start in starts:
        if start + args.length + 1 not in ref:
            break
        a, b, c = ref[start - 1], ref[start], ref[start + 1]
        dt0, dt1 = ticks[start - 2][0], ticks[start - 1][0]
        # Velocity at the tick boundary: interpolate the average velocities
        # of the ticks before and after it.
        w = dt0 / (dt0 + dt1)
        v = [(b[i] - a[i]) / dt0 * (1 - w) + (c[i] - b[i]) / dt1 * w for i in range(3)]
        yaw_rate = wrap(b[3] - a[3]) / dt0 * (1 - w) + wrap(c[3] - b[3]) / dt1 * w
        states.append((start, *b[:3], *v, b[3], yaw_rate))
        if args.write_bin:
            continue
        if args.n64_log:
            out = "\n".join("MR64T " + " ".join(line.split()[2:]) for line in n64_lines
                             if line.startswith("MR64S ") and int(line.split()[1]) == start)
        else:
            cmd = [str(sim), str(args.level), str(args.replay), "from", str(start), *map(str, b[:3]),
                   *map(str, v), str(b[3]), str(yaw_rate), str(args.length)]
            out = subprocess.run(cmd, capture_output=True, text=True, check=True, env=env).stdout
        worst = worst_yaw = worst_v = 0.0
        held = 0
        compared = 0
        prev = b
        for line in out.splitlines():
            if not line.startswith("MR64T "):
                continue
            parts = line.split()
            t = int(parts[1])
            n = [float(x) for x in parts[2:6]]
            r = ref[t + 1]
            worst = max(worst, math.dist(n[:3], r[:3]))
            worst_yaw = max(worst_yaw, abs(wrap(n[3] - r[3])))
            compared += 1
            # Average velocity over the tick, N64 against reference.
            dt_t = ticks[t - 1][0]
            nv = [(n[i] - prev[i]) / dt_t for i in range(3)]
            rv = [(r[i] - ref[t][i]) / dt_t for i in range(3)]
            worst_v = max(worst_v, math.dist(nv, rv))
            prev = n
            held |= int(parts[8], 16)
        results.append({"start": start, "position_error": round(worst, 4),
                        "yaw_error": round(worst_yaw, 4), "velocity_error": round(worst_v, 3),
                        "held": f"{held:04x}", "ticks": compared,
                        "pass": compared == args.length and worst <= args.tolerance and worst_yaw <= args.yaw_tolerance
                        and worst_v <= args.velocity_tolerance})
    if args.write_bin:
        data = bytearray(b"MR64SG01" + struct.pack(">II", len(states), args.length))
        for st in states:
            data += struct.pack(">I8f", *st)
        # Room changes of the reference, for body clocks before each segment.
        names = [r[0] for r in rooms]
        data += struct.pack(">I", len(schedule))
        for item in schedule:
            tick, name = item.split(":")
            data += struct.pack(">II", int(tick), names.index(name))
        args.write_bin.write_bytes(data)
        print(f"{len(states)} segments of {args.length} ticks -> {args.write_bin}")
        return 0
    passed = sum(r["pass"] for r in results)
    errors = sorted(r["position_error"] for r in results)
    summary = {"segments": len(results), "passed": passed, "length_ticks": args.length,
               "median_error": errors[len(errors) // 2] if errors else None,
               "p90_error": errors[int(len(errors) * .9)] if errors else None,
               "worst": sorted(results, key=lambda r: -r["position_error"])[:8]}
    if args.detail:
        args.detail.write_text(json.dumps(results, indent=1) + "\n")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
