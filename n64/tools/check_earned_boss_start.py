"""Compare the earned Temple map checkpoint and its cold Pak restore with gameplay."""
import argparse
import csv
import json
from pathlib import Path
import re

from check_live_chain import FIELDS


def check(host, warm, cold, early=False):
    with host.open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    first = next(row for row in rows if int(row["checkpoint"]))
    last = len(rows) - 1
    samples = sorted({1, last, *range(250, last + 1, 250)})
    if early:
        last = rows.index(first)
        samples = [i for i in samples if i <= last]
    live, reboot = warm.read_text(), cold.read_text()
    actual = re.findall(r"^MR64 chain t1 (.+)$", live, re.MULTILINE)
    expected = [" ".join([str(i), *(rows[i][field] for field in FIELDS)]) for i in samples]
    if actual != expected or (not early and (rows[-1]["room"] != "SEEYA" or rows[-1]["state"] != "4")):
        raise ValueError("Temple did not reproduce the normal route through SEEYA")
    earned = re.search(r"MR64 earned Boss Start room=(\w+) score=(\d+) treasure=(\d+)/(\d+) hats=(\d+) "
                       r"checkpoint=(\d+) stage=([\d.]+)", live)
    if not earned or earned.groups()[:6] != ("PLACEX", first["score"], first["treasure"], "84", "1",
                                            str(int(float(first["stage_seconds"])))):
        raise ValueError("alternate entrance differs from the earned checkpoint")
    notes = re.findall(r"MR64 pak saved slot=A generation=1 bytes=(\d+) pages=\d+ crc=(\w+)", live)
    if len(notes) != (2 if early else 1):
        raise ValueError("Unexpected number of Pak saves")
    if early and (notes[0] == notes[1] or "MR64 campaign entered rom:/rec/" in live):
        raise ValueError("Missing distinct normal note or unexpected Cat entry")
    saved = notes[-1]
    loaded = re.search(r"MR64 pak loaded slot=A generation=1 bytes=(\d+) crc=(\w+)", reboot)
    if not loaded or saved != loaded.groups():
        raise ValueError("cold alternate note does not match the earned save")
    if (f"MR64 title restored rom:/t1x/ generation=1 stage={earned[7]}" not in reboot or
            "DONE ok earned Temple map Boss Start and saved alternate" not in live or
            "DONE ok cold Temple Boss Start and ordinary controls" not in reboot):
        raise ValueError("missing warm save or playable cold restore")
    counts = re.findall(r"^MR64 boss enemies known=(\d+) killed=(\d+) total=(\d+)$", live, re.MULTILINE)
    restored_counts = re.findall(r"^MR64 boss enemies known=(\d+) killed=(\d+) total=(\d+)$", reboot, re.MULTILINE)
    if counts != [("1", "3", "7")] or restored_counts != counts:
        raise ValueError("warm and cold Temple enemy counters differ from the original 3/7")
    if "enemy_total" in first and (first["enemies_killed"], first["enemy_total"]) != counts[0][1:]:
        raise ValueError("portable host checkpoint enemy counts differ")
    return dict(enemies_killed=int(counts[0][1]), enemy_total=int(counts[0][2]), inputs=last, matched_states=len(samples), room=earned[1], score=int(earned[2]),
                treasure=int(earned[3]), total=int(earned[4]), hats=int(earned[5]),
                checkpoint_seconds=int(earned[6]), restored_seconds=float(earned[7]),
                note_bytes=int(saved[0]), crc=saved[1])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("host", type=Path)
    parser.add_argument("warm", type=Path)
    parser.add_argument("cold", type=Path)
    parser.add_argument("--early", action="store_true", help="return to the map immediately after the checkpoint")
    args = parser.parse_args()
    print(json.dumps(check(args.host, args.warm, args.cold, args.early), indent=2))
