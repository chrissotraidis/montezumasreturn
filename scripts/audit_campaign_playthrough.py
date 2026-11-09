#!/usr/bin/env python3
"""Audit the original finish and save handoff in each native campaign run."""

import argparse
import csv
import json
from pathlib import Path
import re

from audit_profile import inspect, read_profile
from inventory_inputs import EXE_SHA256, EXTRACTION, digest
from smoke_native_levels import parse_campaign
from verify_native_feedback import KEYS
from verify_native_profile import PLAYER


FINAL_MOVIE = re.compile(r"smacker: open .*FINAL\.SMK.*1530 frames", re.IGNORECASE)
SMACK_FRAME = re.compile(r"import: .*!\S*SmackDoFrame\b", re.IGNORECASE)
SMACK_CLOSE = re.compile(r"import: .*!\S*SmackClose\b", re.IGNORECASE)
INPUT_KEYS = frozenset(KEYS)


def audit_final_movie(log):
    opening = FINAL_MOVIE.search(log)
    if not opening:
        return False, 0, False
    closing = SMACK_CLOSE.search(log, opening.end())
    frames = sum(1 for _ in SMACK_FRAME.finditer(log, opening.end(),
                                                 closing.start() if closing else len(log)))
    return True, frames, closing is not None


def data_file(directory, name):
    return next((path for path in directory.iterdir() if path.name.lower() == name), directory / name)


def audit_inputs(output):
    sequence = 0
    held = None
    with (output / "keys.csv").open(newline="") as file:
        for row in csv.DictReader(file):
            if any(row.get(field) is None for field in ("sequence", "prior_tick", "held_for_next_tick")):
                raise ValueError(f"{output}: incomplete keyboard transition")
            next_sequence = int(row["sequence"])
            next_held = row["held_for_next_tick"]
            if ((sequence == 0 and (next_sequence != 1 or next_held != ""))
                    or next_sequence <= sequence or int(row["prior_tick"]) != next_sequence - 1
                    or held == "stop" or next_held == held):
                raise ValueError(f"{output}: unexpected input transition at sequence {next_sequence}")
            if next_held not in ("", "stop"):
                names = next_held.split(":")
                if len(set(names)) != len(names) or set(names) - INPUT_KEYS:
                    raise ValueError(f"{output}: input outside original keyboard controls")
            sequence, held = next_sequence, next_held
    if held != "stop":
        raise ValueError(f"{output}: no completed input route")
    return sequence - 1


def audit_stage(output, level, index, previous_save):
    data = output / "data"
    archive_name = f"{level.lower()}.wpr"
    archive_sha = digest(data_file(data, archive_name))
    if (digest(data_file(data, "wmonte.exe")) != EXE_SHA256
            or archive_sha != digest(data_file(EXTRACTION / "DATA", archive_name))):
        raise ValueError(f"{output}: executable or level archive differs from the original disc data")

    # The saved profile in a later process must be the previous game's
    # exact output, as archived by verify_native_feedback --resume-profile.
    before = output / "before.plr"
    if previous_save is None:
        if before.exists():
            raise ValueError(f"{output}: Temple must start with a fresh profile")
    elif read_profile(before) != previous_save:
        raise ValueError(f"{output}: copied save differs from previous stage's result")
    input_stop_tick = audit_inputs(output)
    with (output / "campaign.csv").open(newline="") as file:
        first = finish = None
        expected_tick = 1
        for row in csv.DictReader(file):
            if row["level"].lower() != level.lower():
                continue
            if (row["replay"] != "0" or row["campaign_enabled"] != "1"
                    or row["campaign_index"] != str(index) or row["level_mode"] != "0"):
                raise ValueError(f"{output}: found {level} outside normal campaign play")
            if first is None:
                first = row
            if int(row["tick"]) != expected_tick:
                raise ValueError(f"{output}: missing original gameplay tick {expected_tick}")
            expected_tick += 1
            if row["state"] == "4" and row["exit_flag"] == "1":
                finish = row
                break
    if (not first or first["tick"] != "1" or first["checkpoint"] != "0"
            or first["state"] != "3" or first["exit_flag"] != "0"
            or first["best_time_recorded"] != "0" or not finish
            or not 0 < input_stop_tick < int(finish["tick"])):
        raise ValueError(f"{output}: expected {level} from a fresh stage start to its original finish")
    log = (output / "run.log").read_text(errors="replace")
    if "undeliverable calls: none" not in log:
        raise ValueError(f"{output}: missing the native guest shutdown report")
    save = read_profile(output / "profile" / PLAYER)
    saved = inspect(save)
    record = saved["stages"][index]
    if (saved["highest_unlocked_stage_index"] != index + 1
            or record["best_score"] < int(finish["score"]) or record["best_time_raw"] <= 0):
        raise ValueError(f"{output}: missing original saved result or next unlock")
    final_opened, final_frames, final_closed = audit_final_movie(log)
    return ({
        "level": level, "start_room": first["room"], "finish_room": finish["room"],
        "finish_tick": int(finish["tick"]), "game_seconds": float(finish["stage_seconds"]),
        "lives_at_finish": int(finish["lives"]), "score_at_finish": int(finish["score"]),
        "saved_score": record["best_score"], "saved_time_seconds": record["best_time_raw"],
        "unlock": saved["highest_unlocked_stage_index"],
        "earned_checkpoint": record["boss_start"]["available"],
        "save_sha256": saved["sha256"], "retail_archive_sha256": archive_sha, "run": str(output),
        "opened_original_final_movie": final_opened,
        "final_movie_frames": final_frames,
        "closed_original_final_movie": final_closed,
    }, save)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage_runs", type=Path, nargs="+",
                        help="private input-only run directories in original campaign order")
    parser.add_argument("--allow-prefix", action="store_true",
                        help="report a partial earned chain without marking the campaign complete")
    args = parser.parse_args()
    try:
        campaign = parse_campaign(EXTRACTION / "DATA/monte.ga0")
        n = len(args.stage_runs)
        if n > len(campaign) or (n < len(campaign) and not args.allow_prefix):
            raise ValueError(f"expected {len(campaign)} ordered stages; use --allow-prefix for partial evidence")
        results, previous = [], None
        for i, directory in enumerate(args.stage_runs):
            record, previous = audit_stage(directory.resolve(), campaign[i][0], i, previous)
            results.append(record)
        final_records = inspect(previous)["stages"][:n]
        for final_record, result in zip(final_records, results):
            if (final_record["best_score"] != result["saved_score"]
                    or final_record["best_time_raw"] != result["saved_time_seconds"]):
                raise ValueError(f"last save changed the original result for {result['level']}")
        complete = n == len(campaign)
        if complete and (results[-1]["final_movie_frames"] != 1530
                         or not results[-1]["closed_original_final_movie"]):
            raise ValueError("the last earned run did not play and close all 1530 original finale frames")
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(1, f"campaign audit: {exc}\n")
    print(json.dumps({"complete": complete, "retail_main_stages": len(campaign),
                      "total_gameplay_ticks": sum(r["finish_tick"] for r in results),
                      "grand_total_saved_score": sum(r["best_score"] for r in final_records),
                      "grand_total_saved_seconds": sum(r["best_time_raw"] for r in final_records),
                      "verified_stages": results}, indent=2))


if __name__ == "__main__":
    main()
