#!/usr/bin/env python3
"""Compare a read-only native initial object census with converted room data.

Requires MONTE_ENTITY_OBJECT_AUDIT=1. Counts establish object coverage, not
the correctness of all interactions or subsequently produced objects.
"""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path
import struct


def check(native,assets):
    with native.open(newline="") as source:
        rows=list(csv.DictReader(source))
    if not rows or not {"is_treasure","is_enemy","enabled","vtable"}<=rows[0].keys():
        raise ValueError("native object-audit columns are required")
    first=rows[0]["tick"]
    rows=[row for row in rows if row["tick"]==first and row["id"]!="PLAYER"]
    if len({row["object"] for row in rows})!=len(rows):
        raise ValueError("duplicate native objects in initial census")
    actual_objects=Counter(row["home_room"] for row in rows)
    actual_treasure=Counter(row["home_room"] for row in rows if row["is_treasure"]=="1")
    actual_enemies=Counter(row["home_room"] for row in rows if row["is_enemy"]=="1")
    actual_controllers=Counter(row["home_room"] for row in rows if row["ai"] in ("land","air"))
    manifest=json.loads((assets/"manifest.json").read_text())
    rooms=[row["room"] for row in manifest["rooms"]]
    events=(assets/"events.bin").read_bytes()
    actors=(assets/"actors.bin").read_bytes()
    if events[:8] not in (b"MR64EV01",b"MR64EV02",b"MR64EV03") or actors[:8] not in (b"MR64AC02",b"MR64AC03",b"MR64AC04",b"MR64AC05",b"MR64AC06"):
        raise ValueError("unsupported object census input format")
    stride,name_bytes=(80,8) if actors[:8]==b"MR64AC02" else ((124,16) if actors[:8] in (b"MR64AC04",b"MR64AC05",b"MR64AC06") else (92,16))
    event_stride={b"MR64EV01":72,b"MR64EV02":76,b"MR64EV03":80}[events[:8]]
    count=struct.unpack_from(">H",events,8)[0]
    actor_count,pickup_count=struct.unpack_from(">HH",actors,8)
    expected_objects=Counter(rooms[struct.unpack_from(">h",events,16+event_stride*i+4)[0]] for i in range(count) if not events[16+event_stride*i+7]&8)
    expected_controllers=Counter(rooms[struct.unpack_from(">h",actors,16+stride*i+name_bytes+2)[0]] for i in range(actor_count) if not actors[16+stride*i+name_bytes+5]&8)
    expected_enemies=Counter(rooms[struct.unpack_from(">h",actors,16+stride*i+name_bytes+2)[0]]
                             for i in range(actor_count) if not actors[16+stride*i+name_bytes+5]&2)
    expected_treasure=Counter()
    for i in range(pickup_count):
        _,room,flags=struct.unpack_from(">hhH",actors,16+stride*actor_count+32*i)
        if flags&1 and not flags&2: expected_treasure[rooms[room]]+=1
    checks=dict(objects=actual_objects==expected_objects,
                treasures=actual_treasure==expected_treasure,
                enemies=actual_enemies==expected_enemies,
                controllers=actual_controllers==expected_controllers)
    return dict(passed=all(checks.values()),checks=checks,native_tick=int(first),
                native_read_only=True,player_excluded=True,initial_census_only=True,
                rooms={room:dict(native_objects=actual_objects[room],converted_objects=expected_objects[room],
                                 native_treasures=actual_treasure[room],converted_treasures=expected_treasure[room],
                                 native_enemies=actual_enemies[room],converted_enemies=expected_enemies[room])
                       for room in sorted(set(actual_objects)|set(expected_objects))},
                total_objects=dict(native=len(rows),converted=sum(expected_objects.values())),
                total_treasures=dict(native=sum(actual_treasure.values()),converted=sum(expected_treasure.values())),
                total_enemies=dict(native=sum(actual_enemies.values()),converted=sum(expected_enemies.values())),
                total_controllers=dict(native=sum(actual_controllers.values()),converted=sum(expected_controllers.values())))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("native",type=Path);parser.add_argument("assets",type=Path)
    args=parser.parse_args()
    report=check(args.native,args.assets)
    print(json.dumps(report,indent=2))
    raise SystemExit(0 if report["passed"] else 1)
