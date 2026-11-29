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
    parser.add_argument("--campaign-transition", action="store_true",
                        help="verify the assembled map transfer and Cat Caves controls")
    route = parser.add_mutually_exclusive_group()
    route.add_argument("--entrance-treasure", action="store_true", help="require both entrance staircases and the post-Gog chamber")
    route.add_argument("--treasure-room", action="store_true", help="require all fifteen post-Gog treasures")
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
    expected_base = 25700 if args.entrance_treasure else 20700 if args.treasure_room else 12700
    if args.entrance_treasure:
        expected_pickups = {"CANNY": 1, "NGCAVE": 1, "ENTER": 6, "TREASURE": 15}
        for room, count in expected_pickups.items():
            pickups = sum(int(after["treasure"]) - int(before["treasure"])
                          for before, after in zip(rows, rows[1:]) if after["room"] == room)
            if pickups != count:
                raise SystemExit(f"Expected {count} pickups in {room}, observed {pickups}")
    if args.treasure_room or args.entrance_treasure:
        chamber = [row for row in rows if row["room"] == "TREASURE"]
        expected_chamber = ("15", "30", "25700") if args.entrance_treasure else ("7", "22", "20700")
        if not chamber or (chamber[0]["treasure"], chamber[-1]["treasure"], chamber[-1]["score"]) != expected_chamber:
            raise SystemExit("Host did not collect all fifteen treasures beyond Gog")
    if (int(base), int(hats), int(health_points), int(hat_points), int(total)) != (expected_base, 2, 2500, 5000, expected_base + 7500):
        raise SystemExit(f"Unexpected Temple result breakdown {tally[0]}")
    if abs(float(health) - float(rows[-1]["health"])) > .0001:
        raise SystemExit("Displayed finish health differs from the host")
    transition = {}
    if args.campaign_transition:
        sequence = [
            r"MR64 BEGIN n4_play ram=8",
            r"MR64 campaign entered rom:/t1/ room=CANNY asset=([0-9a-f]{8}) used=(\d+)",
            r"MR64 results base=12700 ",
            r"MR64 menu screen=10 selection=1 ",
            r"MR64 menu screen=10 selection=0 ",
            r"MR64 menu screen=10 selection=1 ",
            r"MR64 earned Temple map score=12700 treasure=8/84 hats=2",
            r"MR64 Temple retired used=(\d+)",
            r"MR64 campaign entered rom:/rec/ room=SEEYA asset=([0-9a-f]{8}) used=(\d+)",
            r"MR64 menu screen=3 selection=0 stage=([.\d]+)",
            r"MR64 menu screen=2 selection=0 stage=([.\d]+)",
            r"MR64 Cat input accepted room=(\w+) hats=3 yaw=([-.\d]+) stage=([.\d]+) used=(\d+)",
            r"MR64 DONE ok Temple map to playable Cat Caves",
        ]
        end = 0
        values = []
        for pattern in sequence:
            match = re.search(pattern, log[end:])
            if not match:
                raise SystemExit(f"Missing campaign transition event matching {pattern}")
            end += match.end()
            values.extend(match.groups())
        temple_id, temple_used, retired, cat_id, cat_used, paused, resumed, room, yaw, stage, final_used = values
        if (cat_id == temple_id or not 0 < int(retired) < min(int(temple_used), int(cat_used))
                or paused != resumed or float(stage) <= float(paused)):
            raise SystemExit("Stage identity, stage retirement or pause/resume check failed")
        transition = dict(cat_start="SEEYA", cat_room_after_input=room, cat_yaw=float(yaw),
                          cat_stage_seconds=float(stage), temple_asset=temple_id, cat_asset=cat_id,
                          allocated_heap=dict(temple=int(temple_used), retired=int(retired),
                                              cat=int(cat_used), after_input=int(final_used)))
    elif "MR64 DONE ok earned Temple results and Play Again" not in log:
        raise SystemExit("Cartridge did not earn results and restart")
    print(json.dumps(dict(inputs=len(rows)-1, matched_samples=len(samples), finish=rows[-1]["room"],
                          score=int(rows[-1]["score"]), treasure=int(rows[-1]["treasure"]),
                          hats=int(hats), health_points=int(health_points), hat_points=int(hat_points),
                          total=int(total), play_again=not args.campaign_transition, **transition), indent=2))


if __name__ == "__main__":
    main()
