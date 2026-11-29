"""Check enemy births and combat deaths on the original and N64 Dragonfly boss routes."""
import argparse
import csv
import json
from pathlib import Path


def check_route(path, *, original):
    totals = []
    previous_killed = 0
    with path.open(newline="") as trace:
        for index, row in enumerate(csv.DictReader(trace)):
            if row["level"].lower() != "waterx" or row["replay"] != "0":
                raise ValueError(f"{path}: left live WATERX before its exit")
            killed, total = int(row["enemies_killed"]), int(row["enemy_total"])
            if index == 0 and (row["room"], killed, total) != ("DROPITX", 0, 1):
                raise ValueError(f"{path}: missing the opening boss")
            if not previous_killed <= killed <= total:
                raise ValueError(f"{path}: invalid combat death count at row {index}")
            previous_killed = killed
            if not totals or total != totals[-1]:
                totals.append(total)
            if row["state"] == "4":
                if (row["room"], row["score"], row["lives"], killed, totals) != (
                        "WATENDX", "2500", "2", 9, [1, 3, 6, 9]):
                    raise ValueError(f"{path}: incomplete Dragonfly swarm at the exit")
                if original and row["exit_flag"] != "1":
                    raise ValueError(f"{path}: missing original exit signal")
                return dict(states=index + 1, births=totals, killed=killed)
    raise ValueError(f"{path}: missing authored exit")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path)
    parser.add_argument("host", type=Path)
    parser.add_argument("cartridge_log", type=Path)
    args = parser.parse_args()
    report = {"original": check_route(args.original, original=True),
              "host": check_route(args.host, original=False)}
    lines = args.cartridge_log.read_text().splitlines()
    required = ("MR64 Dragonfly enemies known=1 killed=9 total=9",
                "MR64 Dragonfly defeated_mask=1ff room=WATENDX score=2500 lives=2 deaths=1")
    if any(line not in lines for line in required) or not any(
            line.startswith("MR64 DONE ok Dragonfly boss and exit ") for line in lines):
        raise SystemExit("Missing the cartridge's nine named defeats or live exit")
    print(json.dumps(report, indent=2))
