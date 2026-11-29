#!/usr/bin/env python3
"""Select an earned Boss Start from a copy of a normal native campaign profile."""
import argparse
import csv
import json
from pathlib import Path

from audit_profile import inspect, read_profile
from verify_native_feedback import ROOT, run_feedback
from verify_native_profile import PLAYER


STAGES = (
    ("t1", None), ("rec", "cat_caves"), ("un", "lair"), ("water", "dragonfly"),
    ("platter", "monkey"), ("flingy", "aztec"), ("t2", "spikes"), ("christ", "rat"), ("wood", "halls"),
)


def boss_menu(fixture):
    # Reuse the map navigation used to earn this profile. Boss Start is the
    # next item after Level Start in the original stage submenu.
    if fixture is None:
        prefix = "wait 4200\nkey SPACE down\nwait 100\nkey SPACE up\nwait 1800\nguestclick 320 126\nwait 1400\n"
    else:
        text = (ROOT / "scripts/fixtures" / f"menu_{fixture}.keys").read_text()
        prefix, _, _ = text.rpartition("key RETURN down")
        if not prefix:
            raise ValueError("missing Level Start menu action")
    return prefix + "key DOWN down\nwait 120\nkey DOWN up\nwait 400\nkey RETURN down\nwait 120\nkey RETURN up\n"


def verify(stage, profile, output, host):
    index, menu = next((i, m) for i, (s, m) in enumerate(STAGES) if s == stage)
    source = profile / PLAYER
    original = read_profile(source)
    stage_record = inspect(original)["stages"][index]
    saved = stage_record["boss_start"]
    if not saved["available"] and stage_record["best_time_raw"] <= 0:
        raise ValueError(f"the supplied profile has no clear or earned Boss Start for {stage}")
    if not saved["available"]:
        # Opening a cleared stage's submenu with no saved checkpoint initializes
        # a new record with all six counters zero.
        saved = dict.fromkeys(saved, 0)
    def opening(frame):
        return None if frame.campaign and frame.campaign["state"] == "3" and frame.tick > 12 else ()
    run_feedback(output, opening, host=host, seconds=45, menu=boss_menu(menu), entity_ids="PLAYER",
                 clock_step=5, resume_profile=profile, close_on_stop=True)
    with (output / "campaign.csv").open(newline="") as stream:
        first = next(csv.DictReader(stream))
    fields = {"enemies_killed": saved["enemies_killed"], "enemy_total": saved["enemy_total"],
              "score": saved["score"], "treasure": saved["treasures_found"],
              "treasure_total": saved["treasure_total"], "campaign_index": index,
              "level_mode": 1, "campaign_enabled": 1, "replay": 0, "lives": 1, "state": 3}
    if (first["level"].lower() != stage + "x" or any(int(first[k]) != v for k, v in fields.items()) or
            abs(float(first["stage_seconds"]) - saved["elapsed_time_raw"] - float(first["next_dt"])) > .002):
        raise ValueError(f"Boss Start did not restore the expected {stage} checkpoint: {first}")
    if original != source.read_bytes() or original != (output / "before.plr").read_bytes():
        raise ValueError("original and copied entry profile differ")
    receipt = dict(entry="checkpoint" if saved["available"] else "stage clear",
                   level=first["level"], room=first["room"], **fields, saved_seconds=saved["elapsed_time_raw"],
                   first_game_seconds=float(first["stage_seconds"]))
    (output / "boss-start.json").write_text(json.dumps(receipt, indent=2) + "\n")
    return receipt


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=[s for s, _ in STAGES])
    parser.add_argument("profile", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--host", type=Path, default=ROOT / "build/native/host")
    args = parser.parse_args()
    print(json.dumps(verify(args.stage, args.profile, args.output, args.host), indent=2))
