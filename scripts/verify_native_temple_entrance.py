#!/usr/bin/env python3
"""Verify both opening gems and both Temple staircases through the original eye gate."""
import argparse
import csv
from pathlib import Path

from fixtures.temple_entrance_treasure import EntranceTreasure, steer
from verify_native_feedback import ROOT, run_feedback


class NativeEntranceCrossing(EntranceTreasure):
    def flex_cross(self):
        yield from self.aim(-1.57)
        # Settle at the middle of the first plank after the eagle fight.
        for _ in range(120):
            yield steer(self.row, self.frame.entities["PLAYER"][0], -17.85, 65.44)
        for _ in range(760):
            x, y, _, _ = self.xyzh()
            if self.room == "CURVE":
                return True
            if x < -21 and y < -3.8:
                break
            z = 65.47 if x > -34 else max(64.82, 65.47 + (x + 34) * .09)
            keys = steer(self.row, self.frame.entities["PLAYER"][0], -48, z)
            if -21.6 < x < -19.85 or -37 < x < -35.25 or -45 < x < -43.65:
                keys.append("ctrl")
            yield keys
        return self.room == "CURVE"


def verify(output, host, through_banks=False):
    route = EntranceTreasure()
    def control(frame):
        row = frame.campaign
        if not row or row["state"] != "3":
            return ()
        if row["room"] == "FLEX":
            return None
        return route.control(frame)
    if through_banks:
        from verify_native_temple_banks import verify as verify_banks
        result = verify_banks(None, output, host, opening=NativeEntranceCrossing())
    else:
        result = run_feedback(output, control, host=host, seconds=100, clock_step=8, entity_ids="PLAYER",
                              frame_every=100000, close_on_stop=True)
    with (output / "campaign.csv").open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    if not rows or rows[0]["room"] != "CANNY" or rows[0]["treasure"] != "0":
        raise ValueError("expected a fresh Temple opening")
    pickups = [after["room"] for before, after in zip(rows, rows[1:])
               if int(after["treasure"]) == int(before["treasure"]) + 1]
    final = result.campaign
    rooms = ["CANNY", "NGCAVE", *(["ENTER"] * 6)]
    expected = dict(campaign_enabled="1", campaign_index="0", level_mode="0", replay="0",
                    treasure="8", treasure_total="84", score="5200", lives="3", room="FLEX")
    if through_banks:
        rooms.extend(["ENTERT"] * 8)
        expected.update(treasure="16", score="11200", room="ENTERT", enemies_killed="2")
    if pickups != rooms or any(final[key] != value for key, value in expected.items()):
        raise ValueError(f"unexpected original entrance route at {final['room']} with pickups {pickups}")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--host", type=Path, default=ROOT / "build/native/host")
    parser.add_argument("--through-banks", action="store_true", help="defeat both eagles and collect eight more treasures in ENTERT")
    args = parser.parse_args()
    frame = verify(args.output, args.host, args.through_banks)
    print(f"Collected {frame.campaign['treasure']}/84 at native tick {frame.tick} in {frame.campaign['room']}")
