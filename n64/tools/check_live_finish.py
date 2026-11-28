"""Compare sampled production controller-loop states with the fixed-clock host."""
import argparse
import csv
import json
from pathlib import Path
import re


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("host", type=Path)
    parser.add_argument("cartridge_log", type=Path)
    args = parser.parse_args()
    with args.host.open(newline="") as source:
        rows = list(csv.DictReader(source))
    if not rows or rows[-1]["state"] != "4" or rows[-1]["room"] != "SEEYA":
        raise SystemExit("Host did not reach the Temple exit")
    log = args.cartridge_log.read_text()
    pattern = (r"MR64 live-route samples=(\d+) room=(\w+) pos=([-\d.]+),([-\d.]+),([-\d.]+) "
               r"score=(\d+) hats=(\d+) treasure=(\d+) stage=([\d.]+)")
    fields = ("room", "player_x", "player_y", "player_z", "score", "lives", "treasure", "stage_seconds")
    expected = list(range(500, len(rows)-1, 500)) + [len(rows)-1]
    samples = re.findall(pattern, log)
    if [int(sample[0]) for sample in samples] != expected:
        raise SystemExit("Missing or unexpected cartridge samples")
    for sequence, *actual in samples:
        if [rows[int(sequence)][field] for field in fields] != actual:
            raise SystemExit(f"Host and cartridge differ after input {sequence}")
    tally = re.findall(r"MR64 results base=(\d+) health=([.\d]+) health_points=(\d+) "
                       r"hats=(\d+) hat_points=(\d+) total=(\d+)", log)
    if len(tally) != 1:
        raise SystemExit("Expected exactly one earned Temple results screen")
    base, health, health_points, hats, hat_points, total = tally[0]
    if (int(base), int(hats), int(health_points), int(hat_points), int(total)) != (12700, 2, 2500, 5000, 20200):
        raise SystemExit(f"Unexpected Temple result breakdown {tally[0]}")
    if abs(float(health) - float(rows[-1]["health"])) > .0001:
        raise SystemExit("Displayed finish health differs from the host")
    if "MR64 DONE ok earned Temple results and Play Again" not in log:
        raise SystemExit("Cartridge did not earn results and restart")
    print(json.dumps(dict(inputs=len(rows)-1, matched_samples=len(samples), finish=rows[-1]["room"],
                          score=int(rows[-1]["score"]), treasure=int(rows[-1]["treasure"]),
                          hats=int(hats), health_points=int(health_points), hat_points=int(hat_points),
                          total=int(total), play_again=True), indent=2))


if __name__ == "__main__":
    main()
