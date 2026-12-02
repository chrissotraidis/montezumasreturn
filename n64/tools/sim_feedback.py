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
import os
from pathlib import Path
import struct
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from verify_native_feedback import Frame, KEYS  # noqa: E402
from mr64rec import ACTIONS  # noqa: E402

# Engine action bits (n64/engine/input.h) for KEYS in order.
ACTION_BITS = [0, 1, 2, 3, 4, 5, 6, 9, 10, 7, 8]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("fixture", help="module under scripts/, e.g. fixtures.temple_waterway")
    parser.add_argument("replay", type=Path, help="write the applied keys here")
    parser.add_argument("--dt", type=float, default=0.016)
    parser.add_argument("--max-ticks", type=int, default=40000)
    parser.add_argument("--assets", type=Path, default=ROOT / "build/n64/fs/t1",
                        help="converted level directory (default: staged Temple)")
    parser.add_argument("--recording", type=Path, help="initial replay header; feedback supplies actual input")
    parser.add_argument("--trace", type=Path, help="also save the simulator's rows")
    parser.add_argument("--entities", type=Path, help="also save the enemy rows (tick,id,x,y,z,health,active)")
    parser.add_argument("--dt-from", type=Path,
                        help="native campaign.csv whose sim_dt column gives each tick's dt")
    parser.add_argument("--inputs-from",type=Path,help="replay a prior key/dt recording through the same physics path")
    parser.add_argument("--inputs-through",type=int,help="use a recorded opening through this many ticks, then continue the feedback fixture")
    parser.add_argument("--require-clear", metavar="ROOM", help="require a finished fixture in this room with campaign state 4")
    args = parser.parse_args()
    module = importlib.import_module(args.fixture)
    recorded=[]
    if args.inputs_from:
        raw=args.inputs_from.read_bytes()
        if raw[:8]!=b"MR64RP01" or len(raw)!=12+6*struct.unpack_from(">I",raw,8)[0]:
            raise ValueError("invalid controller recording")
        recorded=list(struct.iter_unpack(">fH",raw[12:]))
    dts = []
    if args.dt_from:
        with args.dt_from.open(newline="") as f:
            dts = [float(r["sim_dt"]) for r in csv.DictReader(f)]
    env = os.environ.copy()
    if getattr(module, "ENTITY_FRAMES", False):
        env["MR64_ENTITY_FRAMES"] = "1"
    native_matrix_order = getattr(module, "NATIVE_MATRIX_ORDER", False)
    names = list(getattr(module, "ENTITY_NAMES", ()))
    if names:
        names.extend(filter(None, env.get("MR64_ENTITY_NAMES", "").split(",")))
        env["MR64_ENTITY_NAMES"] = ",".join(dict.fromkeys(names))
    sim = subprocess.Popen([os.environ.get("MR64_SIM_BINARY", str(ROOT / "build/n64/sim")), str(args.assets / "level.bin"),
                            str(args.recording or args.assets / "t1rec.bin"), "feedback"],
                           stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1, env=env)
    header = sim.stdout.readline().strip().split(",")
    trace = args.trace.open("w") if args.trace else None
    ents = args.entities.open("w") if args.entities else None
    if ents:
        ents.write("tick,id,x,y,z,health,active,object,initial_health,home_room,kind,enabled"+
                   (",m00,m01,m02,m10,m11,m12,m20,m21,m22" if env.get("MR64_ENTITY_FRAMES") else "")+"\n")
    if trace:
        trace.write(",".join(header) + "\n")
    applied, result, row = [], "max ticks", None
    try:
        for sequence in range(args.max_ticks+1):
            line = sim.stdout.readline()
            entities = {}
            while line.startswith("ENT,"):
                fields=line.strip().split(",")
                _, ident, x, y, z, vx, vy, vz, health, active, home = fields[:11]
                identity,initial_health=fields[11:13] if len(fields)>=13 else ("",health)
                kind=fields[13] if len(fields)>=14 else "0"
                entities.setdefault(ident, []).append(
                    {"id": ident, "x": x, "y": y, "z": z, "vx": vx, "vy": vy, "vz": vz,
                     "health": health, "active": active, "home_room": home,
                     "object":identity,"initial_health":initial_health,"kind":kind,
                     "enabled":fields[14] if len(fields)>=15 else active})
                if len(fields)>=24:
                    # Native callbacks expose column-major matrices. Keep the original
                    # simulator order for fixtures written against portable telemetry.
                    for i in range(3):
                        for j in range(3):
                            index = 3*j+i if native_matrix_order else 3*i+j
                            entities[ident][-1][f"m{i}{j}"] = fields[15+index]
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
                        ents.write(f"{row['tick']},{ident},{e['x']},{e['y']},{e['z']},{e['health']},{e['active']},{e['object']},{e['initial_health']},{e['home_room']},{e['kind']},{e['enabled']}"+
                                   (","+",".join(e.get(f"m{i}{j}","") for i in range(3) for j in range(3)) if env.get("MR64_ENTITY_FRAMES") else "")+"\n")
            entity = {"id": "PLAYER", "x": row["player_x"], "y": row["player_y"], "z": row["player_z"],
                      "vx": row["vx"], "vy": row["vy"], "vz": row["vz"]}
            entities["PLAYER"] = [entity]
            # Native callbacks observe the completed update's interval and keys.
            previous_dt, held = applied[-1] if applied else (0, 0)
            row["sim_dt"] = str(previous_dt)
            row["active_scans"] = ":".join(f"{scan:02x}" for scan, bit in ACTIONS.items() if held >> bit & 1)
            frame = Frame(sequence, int(row["tick"]), row, entities)
            if sequence==args.max_ticks:
                break
            try:
                feedback_keys=module.control(frame) if args.inputs_through is not None else None
                if args.inputs_from and (args.inputs_through is None or sequence<args.inputs_through):
                    keys=([name for name,bit in zip(KEYS,ACTION_BITS) if recorded[sequence][1]>>bit&1]
                          if sequence<len(recorded) else None)
                else:
                    keys = feedback_keys if args.inputs_through is not None else module.control(frame)
            except ValueError as exc:
                result = f"fixture stopped: {exc}"
                break
            if keys is None:
                result = "fixture finished"
                break
            names = set(keys)
            mask = sum(1 << i for i, k in enumerate(KEYS) if k in names)
            held = sum(1 << ACTION_BITS[i] for i, k in enumerate(KEYS) if k in names)
            dt = recorded[sequence][0] if args.inputs_from and sequence<len(recorded) and (args.inputs_through is None or sequence<args.inputs_through) else (dts[sequence] if sequence < len(dts) else args.dt)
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
    if row is None:
        print("simulator ended before its first state row",file=sys.stderr)
        return 1
    print(f"{result} after {len(applied)} ticks; last room {row['room']} at "
          f"({float(row['player_x']):.2f}, {float(row['player_y']):.2f}, {float(row['player_z']):.2f}) "
          f"score {row['score']}")
    # With MR64_TREASURE_ENTITIES, list the collectible treasure still present.
    for e in entities.get("TREASURE", ()):
        print(f"remaining treasure {e['home_room']} pickup={e.get('object', '')} at "
              f"({float(e['x']):.2f}, {float(e['y']):.2f}, {float(e['z']):.2f})")
    if args.require_clear and (result != "fixture finished" or row["room"] != args.require_clear or row["state"] != "4"):
        print(f"expected a completed stage in {args.require_clear}, saw {row['room']} state {row['state']}", file=sys.stderr)
        return 1
    return 0 if sim.returncode==0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
