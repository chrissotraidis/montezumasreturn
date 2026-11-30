"""Compare sampled production controller-loop states with the fixed-clock host."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import re


def perfect_frame_path(run_directory):
    frames = json.loads((run_directory / "result.json").read_text())["frames"]
    if len(frames) != 1 or not re.fullmatch(r"frame-[0-9]+\.png", frames[0]):
        raise ValueError("expected the single earned results framebuffer")
    return run_directory / frames[0]


def check_perfect_frame(path):
    from PIL import Image

    with Image.open(path) as source:
        if source.size != (320, 240):
            raise ValueError("unexpected framebuffer dimensions")
        image = source.convert("RGB")
    # Play time varies with the route. The scorecard and its controls are fixed.
    image.paste((0, 0, 0), (62, 138, 96, 150))
    tablet = image.crop((22, 22, 298, 218))
    digest = hashlib.sha256(tablet.tobytes()).hexdigest()
    if digest != "1068125b77b97049a87385757d1e6b32cc637a9fa76269dbc3a947c85f7832f6":
        raise ValueError("earned perfect Temple scorecard pixels differ from the reviewed capture")
    return digest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("host", type=Path)
    parser.add_argument("cartridge_log", type=Path)
    parser.add_argument("--campaign-transition", action="store_true",
                        help="verify the assembled map transfer and Cat Caves controls")
    frame_check = parser.add_mutually_exclusive_group()
    frame_check.add_argument("--check-perfect-frame", action="store_true",
                        help="verify the earned scorecard in the ares capture beside the cartridge log")
    frame_check.add_argument("--decoded-perfect-frame", type=Path, metavar="DIRECTORY",
                             help="check the scorecard decoded from the Android log by decode_core_frames.py")
    route = parser.add_mutually_exclusive_group()
    route.add_argument("--perfect-temple", dest="route", action="store_const", const="perfect",
                       help="verify all 84 pickups, the earned results and restart")
    route.add_argument("--lift-gems", dest="route", action="store_const", const="lift",
                       help="check every cartridge pickup, including both Waterway pearls and all three lift gems")
    route.add_argument("--james-handle", dest="route", action="store_const", const="handle",
                       help="require the eleven JAMES pearls collected on the moving handle")
    route.add_argument("--entrance-treasure", dest="route", action="store_const", const="entrance", help="require both entrance staircases and the post-Gog chamber")
    route.add_argument("--treasure-room", dest="route", action="store_const", const="chamber", help="require all fifteen post-Gog treasures")
    parser.add_argument("--authored-slide", action="store_true",
                        help="use the perfect route that collects its second shared-room treasure in JEFFER")
    args = parser.parse_args()
    if args.authored_slide and args.route != "perfect":
        parser.error("--authored-slide requires --perfect-temple")
    if (args.check_perfect_frame or args.decoded_perfect_frame) and args.route != "perfect":
        parser.error("checking the scorecard requires --perfect-temple")
    with args.host.open(newline="") as source:
        rows = list(csv.DictReader(source))
    if not rows or rows[-1]["state"] != "4" or rows[-1]["room"] != "SEEYA":
        raise SystemExit("Host did not reach the Temple exit")
    log = re.sub(r"^mupen64plus: IS64: ", "", args.cartridge_log.read_text(), flags=re.MULTILINE)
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
    expected_base, finish_count, expected_hats, health_award = {
        "perfect": (61450, 84, 1, 4000),
        None: (12700, 8, 2, 2500), "chamber": (20700, 22, 2, 2500),
        "entrance": (25700, 30, 2, 2500), "handle": (39950, 48, 1, 4000), "lift": (43450, 52, 1, 4000),
    }[args.route]
    if args.authored_slide:
        # This route reaches SEEYA with 0.80 health. Counting down the
        # original 16 ms health tally crosses nine 500-point steps.
        if abs(float(rows[-1]["health"]) - .8) > .0001:
            raise SystemExit("Expected the authored slide route to finish at 0.80 health")
        health_award = 4500
    if args.route in ("entrance", "handle", "lift", "perfect"):
        expected_pickups = {"CANNY": 1, "NGCAVE": 1, "ENTER": 6, "TREASURE": 15}
        if args.route in ("handle", "lift", "perfect"):
            expected_pickups.update(SECROT=2, AC=5, JAMES=11)
        if args.route == "perfect":
            expected_pickups.update(AC=15, DRUM=13, ENTERT=8, BRIDGE=4, SECTOUP=1, JEFFER=1, EXIT=1)
        if args.authored_slide:
            expected_pickups.update(SECROT=1, JEFFER=2)
        if args.route in ("lift", "perfect"):
            expected_pickups.update(UPWEGO=3, WATERWAY=2)
            expected_events = [(str(i), row["room"], row["treasure"], row["score"], row["locomotion"])
                               for i, row in enumerate(rows[1:], 1) if row["treasure"] != rows[i-1]["treasure"]]
            actual_events = re.findall(r"^MR64 live pickup input=(\d+) room=(\w+) count=(\d+) score=(\d+) locomotion=(\d+)$",
                                       log, re.MULTILINE)
            if actual_events != expected_events:
                raise SystemExit("Cartridge pickup inputs differ from the host")
        for room, count in expected_pickups.items():
            pickups = [(int(after["treasure"]) - int(before["treasure"]), after) for before, after in zip(rows, rows[1:])
                       if after["room"] == room and int(after["treasure"]) > int(before["treasure"])]
            if sum(gained for gained, _ in pickups) != count or (
                    room in ("JAMES", "UPWEGO", "AC") and any(row["locomotion"] != "4" for _, row in pickups)):
                raise SystemExit(f"Expected {count} pickups on the route through {room}")
    if args.route:
        chamber = [row for row in rows if row["room"] == "TREASURE"]
        if not chamber or tuple(map(int, (chamber[0]["treasure"], chamber[-1]["treasure"], chamber[-1]["score"]))) != (
                finish_count - 15, finish_count, expected_base):
            raise SystemExit("Host did not collect all fifteen treasures beyond Gog")
    hat_award = (expected_hats - 1) * 5000
    if tuple(map(int, (base, hats, health_points, hat_points, total))) != (
            expected_base, expected_hats, health_award, hat_award, expected_base + health_award + hat_award):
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
    if args.check_perfect_frame:
        transition["scorecard_rgb_sha256"] = check_perfect_frame(perfect_frame_path(args.cartridge_log.parent))
    if args.decoded_perfect_frame:
        starts = re.findall(r"^MR64FB BEGIN (\d+) 320 240 2$", log, re.M)
        ends = re.findall(r"^MR64FB END (\d+)$", log, re.M)
        if len(starts) != 1 or ends != starts:
            raise SystemExit("Expected one complete Android scorecard capture")
        transition["scorecard_rgb_sha256"] = check_perfect_frame(args.decoded_perfect_frame / f"frame-{starts[0]}.png")
    print(json.dumps(dict(inputs=len(rows)-1, matched_samples=len(samples), finish=rows[-1]["room"],
                          score=int(rows[-1]["score"]), treasure=int(rows[-1]["treasure"]),
                          hats=int(hats), health_points=int(health_points), hat_points=int(hat_points),
                          total=int(total), play_again=not args.campaign_transition, **transition), indent=2))


if __name__ == "__main__":
    main()
