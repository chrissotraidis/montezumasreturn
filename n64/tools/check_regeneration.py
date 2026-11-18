#!/usr/bin/env python3
"""Check native/ROM life loss, respawn and preservation of damaged enemies."""
import argparse
import csv
import json
import math
from pathlib import Path


def losses(path):
    with path.open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    return [(rows[i-1], rows[i], rows[min(i+1, len(rows)-1)]) for i in range(1, len(rows))
            if int(rows[i]["lives"]) < int(rows[i-1]["lives"])]


def health_states(path, ticks):
    remaining, states, current, initial = sorted(set(ticks)), {}, {}, {}
    with path.open(newline="") as stream:
        for row in csv.DictReader(stream):
            tick = int(row["tick"])
            while remaining and tick > remaining[0]:
                states[remaining.pop(0)] = dict(current)
            name = row["id"]
            if name and name != "PLAYER" and row.get("health"):
                hp = float(row["health"])
                initial.setdefault(name, hp)
                current[name] = hp
    for tick in remaining:
        states[tick] = dict(current)
    return initial, states


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path)
    parser.add_argument("actual", type=Path)
    parser.add_argument("--reference-entities", required=True, type=Path)
    parser.add_argument("--actual-entities", required=True, type=Path)
    args = parser.parse_args()
    ref, actual = losses(args.reference), losses(args.actual)
    rt = [int(b["tick"]) + d for _, b, _ in ref for d in (-1, 1)]
    at = [int(b["tick"]) + d for _, b, _ in actual for d in (-1, 1)]
    ri, rh = health_states(args.reference_entities, rt)
    ai, ah = health_states(args.actual_entities, at)
    results = []
    for (before, expected, settled), (old, observed, actual_settled) in zip(ref, actual):
        native_tick, tick = int(expected["tick"]), int(observed["tick"])
        error = math.dist([float(expected[k]) for k in ("player_x", "player_y", "player_z")],
                          [float(observed[k]) for k in ("player_x", "player_y", "player_z")])
        persistent = [name for name, hp in rh[native_tick - 1].items()
                      if 0 < hp < ri[name] and abs(rh[native_tick + 1].get(name, -999) - hp) < .001]
        preserved = all(0 < ah[tick - 1].get(name, 0) < ai.get(name, 0) and
                        abs(ah[tick + 1].get(name, -999) - ah[tick - 1][name]) < .001
                        for name in persistent)
        checks = dict(lives=int(old["lives"]) - int(observed["lives"]) == 1 and
                           observed["lives"] == expected["lives"],
                      position=error < .001, room=observed["room"] == expected["room"],
                      # Native telemetry exposes the old yaw on the warp row;
                      # the next update exposes the regeneration DIRECTION.
                      settled_facing=abs(float(actual_settled["yaw"]) - float(settled["yaw"])) < .001,
                      health=float(observed["health"]) == 1,
                      checkpoint=observed["checkpoint"] == expected["checkpoint"],
                      score=old["score"] == observed["score"] == expected["score"],
                      treasure=old["treasure"] == observed["treasure"] == expected["treasure"],
                      enemy_damage=preserved)
        results.append(dict(passed=all(checks.values()), checks=checks, tick=tick,
                            position_error=error, preserved_enemies=persistent))
    passed = bool(ref) and len(ref) == len(actual) and all(r["passed"] for r in results)
    print(json.dumps(dict(passed=passed, native_losses=len(ref), actual_losses=len(actual),
                          regenerations=results), indent=2))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
