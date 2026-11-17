#!/usr/bin/env python3
"""Drive the host simulator with a native route fixture (scripts/fixtures).

The simulator prints a campaign row per tick; this calls the fixture's
control(frame) and answers with the held keys and the tick's dt. The keys
and dts actually applied are written as an N64 replay (MR64RP01, no key
lead), so the n4 ROM can play exactly the same run.
"""
import argparse
import csv
import importlib
import io
from pathlib import Path
import struct
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from verify_native_feedback import Frame, KEYS  # noqa: E402

# Engine action bits (n64/engine/input.h) for KEYS in order.
ACTION_BITS = [0, 1, 2, 3, 4, 5, 6, 9, 10, 7, 8]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("fixture", help="module under scripts/, e.g. fixtures.temple_waterway")
    parser.add_argument("replay", type=Path, help="write the applied keys here")
    parser.add_argument("--dt", type=float, default=0.016)
    parser.add_argument("--max-ticks", type=int, default=40000)
    parser.add_argument("--trace", type=Path, help="also save the simulator's rows")
    parser.add_argument("--entities", type=Path, help="also save the enemy rows (tick,id,x,y,z,health,active)")
    parser.add_argument("--dt-from", type=Path,
                        help="native campaign.csv whose sim_dt column gives each tick's dt")
    args = parser.parse_args()
    module = importlib.import_module(args.fixture)
    dts = []
    if args.dt_from:
        with args.dt_from.open(newline="") as f:
            dts = [float(r["sim_dt"]) for r in csv.DictReader(f)]
    sim = subprocess.Popen([str(ROOT / "build/n64/sim"), str(ROOT / "build/n64/fs/t1/level.bin"),
                            str(ROOT / "build/n64/fs/t1/t1rec.bin"), "feedback"],
                           stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1)
    header = sim.stdout.readline().strip().split(",")
    trace = args.trace.open("w") if args.trace else None
    ents = args.entities.open("w") if args.entities else None
    if ents:
        ents.write("tick,id,x,y,z,health,active\n")
    if trace:
        trace.write(",".join(header) + "\n")
    applied, result = [], "max ticks"
    try:
        for sequence in range(args.max_ticks):
            line = sim.stdout.readline()
            entities = {}
            while line.startswith("ENT,"):
                _, ident, x, y, z, vx, vy, vz, health, active, home = line.strip().split(",")
                entities.setdefault(ident, []).append(
                    {"id": ident, "x": x, "y": y, "z": z, "vx": vx, "vy": vy, "vz": vz,
                     "health": health, "active": active, "home_room": home})
                line = sim.stdout.readline()
            if not line:
                result = "simulator ended"
                break
            if trace:
                trace.write(line)
            row = next(csv.DictReader(io.StringIO(line), fieldnames=header))
            if ents:
                for ident, rows in entities.items():
                    for e in rows:
                        ents.write(f"{row['tick']},{ident},{e['x']},{e['y']},{e['z']},{e['health']},{e['active']}\n")
            entity = {"id": "PLAYER", "x": row["player_x"], "y": row["player_y"], "z": row["player_z"],
                      "vx": row["vx"], "vy": row["vy"], "vz": row["vz"]}
            entities["PLAYER"] = [entity]
            frame = Frame(sequence, int(row["tick"]), row, entities)
            try:
                keys = module.control(frame)
            except ValueError as exc:
                result = f"fixture stopped: {exc}"
                break
            if keys is None:
                result = "fixture finished"
                break
            names = set(keys)
            mask = sum(1 << i for i, k in enumerate(KEYS) if k in names)
            held = sum(1 << ACTION_BITS[i] for i, k in enumerate(KEYS) if k in names)
            dt = dts[sequence] if sequence < len(dts) else args.dt
            applied.append((dt, held))
            sim.stdin.write(f"{mask:x} {dt}\n")
    finally:
        try:
            sim.stdin.write("STOP\n")
            sim.stdin.close()
        except OSError:
            pass
        sim.wait(5)
        if trace:
            trace.close()
    out = bytearray(b"MR64RP01" + struct.pack(">I", len(applied)))
    for dt, held in applied:
        out += struct.pack(">fH", dt, held)
    args.replay.write_bytes(out)
    print(f"{result} after {len(applied)} ticks; last room {row['room']} at "
          f"({float(row['player_x']):.2f}, {float(row['player_y']):.2f}, {float(row['player_z']):.2f}) "
          f"score {row['score']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
