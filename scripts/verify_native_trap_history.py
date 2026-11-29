#!/usr/bin/env python3
"""Play TRAP from an eligible private Lair profile and verify the saved bonus result."""
import argparse
import json
import os
from pathlib import Path

from audit_profile import inspect, read_profile
from fixtures.bonus3_native import control
from verify_native_boss_start import boss_menu
from verify_native_feedback import ROOT, run_feedback
from verify_native_profile import PLAYER


def verify(profile, entities, output, host, stop_after):
    def record(data):
        stage = inspect(data)["stages"][2]
        return stage["bonus_state_raw"], stage["best_treasure_percent"]

    source = read_profile(profile / PLAYER)
    state, best = record(source)
    if state not in (1, 2):
        raise ValueError("Lair bonus access is required in the supplied profile")
    os.environ.update(MR64_TRAP_HOST_ENTITIES=str(entities.resolve()),
                      MONTE_ENTITY_ANONYMOUS_ROOM="TRAP", MONTE_ENTITY_OBJECT_AUDIT="1")
    menu, confirm = boss_menu("lair").rsplit("key RETURN down", 1)
    menu += "key DOWN down\nwait 120\nkey DOWN up\nwait 400\nkey RETURN down" + confirm
    def drive(frame):
        row = frame.campaign
        if row and row["level"] == "bonus3" and int(row["treasure"]) >= stop_after:
            return ()
        return control(frame)

    result = run_feedback(output, drive, host=host, seconds=60, entity_ids="PLAYER", clock_step=5,
                          frame_every=1000000, resume_profile=profile, menu=menu, terminal_level="bonus3",
                          perfect_bonus=stop_after == 58, bonus_timeout=stop_after < 58, campaign_index=2)
    found, total = int(result.campaign["treasure"]), int(result.campaign["treasure_total"])
    expected = (2 if found == total else state, max(best, 100 * found // total))
    after = record(read_profile(output / "profile" / PLAYER))
    if total != 58 or found != stop_after or after != expected:
        raise ValueError(f"unexpected TRAP result {found}/{total} or bonus history {after}, expected {expected}")
    if source != read_profile(profile / PLAYER) or source != read_profile(output / "before.plr"):
        raise ValueError("profile comparison failed")
    receipt = dict(before_state=state, before_percent=best, treasure=found, total=total,
                   state=after[0], best_percent=after[1], tick=result.tick, timer=float(result.campaign["timer"]))
    (output / "bonus-history.json").write_text(json.dumps(receipt, indent=2) + "\n")
    return receipt


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", type=Path)
    parser.add_argument("entities", type=Path, help="host TRAP treasure identity table")
    parser.add_argument("output", type=Path)
    parser.add_argument("--host", type=Path, default=ROOT / "build/native/host")
    parser.add_argument("--stop-after", type=int, choices=(11, 58), default=58)
    args = parser.parse_args()
    print(json.dumps(verify(args.profile, args.entities, args.output, args.host, args.stop_after), indent=2))
