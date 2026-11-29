"""Match every fixed-clock Lair controller sample between both earned campaign maps."""
import argparse
import csv
import json
from pathlib import Path
import re


def compare(host, log):
    with host.open(newline="") as source:
        rows = list(csv.DictReader(source))
    if rows[0]["room"] != "ASTARTT" or rows[-1]["room"] != "UNDONE" or rows[-1]["state"] != "4":
        raise ValueError("Host route did not complete Lair from its original entrance")
    data = log.read_text()
    markers = ("title restored rom:/rec/", "transfer image Cat-results", "transfer image Lair-map",
               "campaign entered rom:/un/ room=ASTARTT", "transfer image Lair-entry", "transfer image Lair-results",
               "transfer image Dragonfly-map", "campaign entered rom:/water/ room=WENTER",
               "transfer image Dragonfly-entry", "DONE ok full live Lair and earned Dragonfly")
    end = 0
    for marker in markers:
        start = data.find(marker, end)
        if start < 0:
            raise ValueError(f"Missing or unordered {marker}")
        end = start + len(marker)
    samples = re.findall(r"^MR64 live Lair (\d+) ([^\n]+)$", data, re.MULTILINE)
    if len(samples) != len(rows)-1:
        raise ValueError(f"Expected {len(rows)-1} samples, found {len(samples)}")
    fields = ("room", "player_x", "player_y", "player_z", "yaw", "stage_seconds", "health", "score", "lives", "treasure")
    for i, ((number, sample), row) in enumerate(zip(samples, rows[1:]), 1):
        if int(number) != i or sample.split() != [row[k] for k in fields]:
            raise ValueError(f"Lair input {i}: {sample} vs {[row[k] for k in fields]}")
    return {"matched_inputs": len(samples), "score": int(rows[-1]["score"]), "hats": int(rows[-1]["lives"]),
            "treasure": int(rows[-1]["treasure"]), "exit": rows[-1]["room"], "next": "WENTER"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("host", type=Path)
    parser.add_argument("log", type=Path)
    args = parser.parse_args()
    print(json.dumps(compare(args.host, args.log), indent=2))
