#!/usr/bin/env python3
"""Compare route event order with a native campaign, without equating tick times.

Both inputs are private CSV traces. Room transitions, score changes and
enemy death order must match, and the actual trace must reach state 4 in
the reference finish room with its score. This is an event check, not a
position, timing, damage or rendering check.
"""
import argparse
import csv
import itertools
import json
from pathlib import Path


def campaign(path):
    with path.open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    if not rows:
        raise ValueError(f"empty campaign: {path}")
    rooms = [name for name, _ in itertools.groupby(r["room"] for r in rows)]
    changes, score = [], int(rows[0]["score"])
    for row in rows[1:]:
        value = int(row["score"])
        if value != score:
            changes.append([row["room"], score, value])
            score = value
    finish = next((r for r in rows if r["state"] == "4"), None)
    return rooms, changes, finish


def deaths(path):
    living, dead = set(), {}
    with path.open(newline="") as stream:
        for row in csv.DictReader(stream):
            name = row["id"]
            if not name or name == "PLAYER" or not row.get("health"):
                continue
            health = float(row["health"])
            if health > 0:
                living.add(name)
            elif name in living:
                dead.setdefault(name, int(row["tick"]))
    return [name for name, tick in sorted(dead.items(), key=lambda item: (item[1], item[0]))]


def compare(reference, actual, reference_entities, actual_entities):
    rr, rs, rf = campaign(reference)
    ar, ass, af = campaign(actual)
    rk, ak = deaths(reference_entities), deaths(actual_entities)
    checks = dict(rooms=rr == ar, scores=rs == ass, kills=rk == ak,
                  complete=bool(rf and af and rf["room"] == af["room"]
                                and rf["score"] == af["score"]))
    result = dict(passed=all(checks.values()), checks=checks, rooms=len(ar),
                  score_changes=len(ass), kills=ak,
                  finish={k: af[k] for k in ("tick", "room", "score", "state")} if af else None)
    if not checks["rooms"]:
        result["room_difference"] = dict(reference=rr, actual=ar)
    if not checks["scores"]:
        result["score_difference"] = dict(reference=rs, actual=ass)
    if not checks["kills"]:
        result["kill_difference"] = dict(reference=rk, actual=ak)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path)
    parser.add_argument("actual", type=Path)
    parser.add_argument("--reference-entities", required=True, type=Path)
    parser.add_argument("--actual-entities", required=True, type=Path)
    args = parser.parse_args()
    result = compare(args.reference, args.actual, args.reference_entities, args.actual_entities)
    print(json.dumps(result, indent=2))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
