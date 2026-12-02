"""Compare the completed fixed-clock campaign stages against their independent host traces."""
import argparse
import csv
import json
import re
from pathlib import Path


FIELDS = ("room", "player_x", "player_y", "player_z", "yaw", "stage_seconds", "health", "score", "lives", "treasure")


def dragonfly_bonus_access(temple_trace):
    """Bonus access after earning Dragonfly's: an 84/84 Temple also opens its own."""
    with Path(temple_trace).open(newline="") as f:
        rows = list(csv.DictReader(f))
    return 8 | (1 if rows and rows[-1]["treasure"] == "84" else 0)


def check(log, traces, circus_start=None, ending_start=None, earned_bonus=False, earned_temple_bonus=False):
    lines = log.read_text().splitlines()
    markers = [line for line in lines if line.startswith("MR64 campaign entered ")]
    skip = {}
    tour = ending_start == "boss-map"
    if earned_temple_bonus:
        earned_bonus = True
        stages = ("t1", "bonus1")
        entries = (*stages, "t1", "rec")
        completion_marker = "DONE ok earned Temple bonus perfect and map saved in Cat"
        if ("MR64 saved bonus access=1 perfect=1 stage=1" not in lines or
                not any(line.startswith("MR64 pak saved slot=A generation=1 ") for line in lines)):
            raise ValueError("Expected earned Temple bonus access and a new Cat Caves Pak note")
    elif earned_bonus:
        stages = ("t1", "rec", "un", "water", "bonus4")
        saved_bonus = any(line.startswith("MR64 DONE ok earned Dragonfly bonus perfect and map saved in Monkey ") for line in lines)
        entries = (*stages, "water", "platter") if saved_bonus else (*stages, "water")
        access = dragonfly_bonus_access(traces[0])
        if saved_bonus and (f"MR64 saved bonus access={access} perfect=8 stage=4" not in lines or
                            not any(line.startswith("MR64 pak saved slot=A generation=1 ") for line in lines)):
            raise ValueError("missing earned perfect bonus counters or first Pak generation")
        completion_marker = "DONE ok earned Dragonfly bonus perfect and map"
    elif ending_start:
        if ending_start == "rat":
            stages = ("christ", "wood")
            completion = "Rat tail Halls ending"
            skip["christ"] = 24832
        elif ending_start == "monkey":
            stages = ("platter", "flingy", "t2", "christ", "wood")
            completion = "Monkey tail Circus Spikes Rat Halls ending"
            skip["platter"] = 43000
        else:
            stages = ("t1", "rec", "un", "water", "platter", "flingy", "t2", "christ", "wood")
            completion = "full campaign ending"
            if lines.count("MR64 menu new_game stage=0.000000 score=0") != 1:
                raise ValueError("Expected one fresh New Game")
            if any(line.startswith("MR64 pak loaded ") for line in lines):
                raise ValueError("New Game chain restored a Pak note")
            expected_maps = [*range(1, 9), 8]
            maps = [int(line.split("selection=")[1].split()[0]) for line in lines
                    if line.startswith("MR64 menu screen=10 selection=")]
            if tour:
                expected_maps.extend(range(7, -1, -1))
            if maps != expected_maps:
                raise ValueError(f"Unexpected New Game map selections: {maps}")
        # Halls is reopened after the movie to present the saved results.
        entries = (*stages, "wood") if ending_start in ("new", "boss-map") else ("t1", *stages, "wood")
        if tour:
            entries += tuple(entry for stem in reversed(stages) for entry in (stem + "x", stem))
            if not any(line.startswith("MR64 DONE ok live full campaign ending chain and nine earned Boss Starts ") for line in lines):
                raise ValueError("Missing completed Boss Start tour")
        if len(traces) != len(stages) or "MR64 campaign ending presented=1530" not in lines:
            raise ValueError("Missing normal campaign traces or complete ending")
    elif circus_start is None:
        if len(traces) not in (3, 4):
            raise ValueError("Supply three or four completed stage traces")
        entries = ("t1", "rec", "un", "water", "platter")[:len(traces)+1]
        stages = entries[:-1]
        completion = "Temple Cat Lair Dragonfly" if len(traces) == 4 else "Temple Cat Lair"
    else:
        if len(traces) != 3 or circus_start < 0:
            raise ValueError("Supply Circus, Spikes and Rat traces and the saved Circus input index")
        entries = ("t1", "flingy", "t2", "christ", "wood")
        stages = entries[1:-1]
        completion = "Circus tail Spikes Rat"
        skip["flingy"] = circus_start
    if [line.split()[3] for line in markers] != [f"rom:/{stage}/" for stage in entries]:
        raise ValueError("Unexpected stage entry order")
    if earned_bonus:
        if len(traces) != len(stages) or lines.count("MR64 menu new_game stage=0.000000 score=0") != 1:
            raise ValueError("Expected all earned stage traces from one New Game")
        if any(line.startswith("MR64 pak loaded ") for line in lines):
            raise ValueError("Earned bonus chain restored a Pak note")
    else:
        completion_marker = f"DONE ok live {completion} chain"
    if not any(completion_marker in line for line in lines):
        raise ValueError("Missing final playable stage entry")
    report = {}
    if tour:
        visits = [line for line in lines if line.startswith("MR64 tour ")]
        if len(visits) != len(stages):
            raise ValueError("Expected nine playable alternate entrances")
        rooms = ("PLACEX", "ZX", "SURFACEX", "DROPITX", "GONE2X", "KGROOMX", "SWITCHDX", "RBOSSX", "MROOMX")
        totals = (84, 88, 129, 60, 113, 99, 109, 84, 69)
    for stage_index, (stage, trace) in enumerate(zip(stages, traces)):
        with trace.open(newline="") as file:
            rows = list(csv.DictReader(file))
        rows = rows[skip.get(stage, 0):]
        count = len(rows) - 1
        if rows[-1]["state"] != ("6" if stage.startswith("bonus") else "4"):
            raise ValueError(f"Incomplete {stage} oracle")
        prefix = f"MR64 chain {stage} "
        samples = [line[len(prefix):].split() for line in lines if line.startswith(prefix)]
        expected = sorted({1, count, *range(250, count + 1, 250)})
        if [int(sample[0]) for sample in samples] != expected:
            raise ValueError(f"Missing samples for {stage}")
        for index, sample in zip(expected, samples):
            oracle = [rows[index][field] for field in FIELDS]
            if sample[1:] != oracle:
                raise ValueError(f"{stage} input {index} differs: {sample[1:]} vs {oracle}")
        report[stage] = {"inputs": count, "sampled_states": len(expected), "exit": rows[-1]["room"],
                         "points": int(rows[-1]["score"]), "hats": int(rows[-1]["lives"])}
        if tour:
            checkpoint = next(row for row in rows if int(row["checkpoint"]))
            if stage == "t2":
                # ENDOR first unlocks Boss Start. Entering SWITCHD records the
                # later, richer checkpoint used by the original skull encounter.
                checkpoint = next(row for row in rows if row["room"] == "SWITCHD" and int(row["checkpoint"]))
            receipt = re.fullmatch(r"MR64 tour stage=(\d+) root=rom:/(\w+)/ room=(\w+) score=(\d+) "
                                   r"treasure=(\d+)/(\d+) seconds=(\d+) hats=(\d+) frame=(\d+)", visits[-1-stage_index])
            expected = (str(stage_index), stage + "x", rooms[stage_index], checkpoint["score"],
                        checkpoint["treasure"], str(totals[stage_index]), str(int(float(checkpoint["stage_seconds"]))), "1")
            if not receipt or receipt.groups()[:-1] != expected:
                raise ValueError(f"{stage} Boss Start differs from the normal host checkpoint: {visits[-1-stage_index]}")
            report[stage]["boss_start"] = dict(room=receipt[3], score=int(receipt[4]), treasure=int(receipt[5]),
                                               total=int(receipt[6]), seconds=int(receipt[7]), frame=int(receipt[9]))
    if ending_start:
        # The regular Halls results must be restored *after* the movie, before the map.
        finish = report["wood"]
        movie = lines.index("MR64 campaign ending presented=1530")
        timings = [re.fullmatch(r"MR64 campaign ending frame=(\d+) seconds=([\d.]+) audio=([\d.]+)", line)
                   for line in lines[:movie] if line.startswith("MR64 campaign ending frame=")]
        if any(match is None for match in timings) or [int(match[1]) for match in timings] != [*range(0, 1501, 150), 1529]:
            raise ValueError("Missing ending playback checkpoints")
        if any(abs(float(match[2]) - int(match[1]) / 15) > .001 or
               abs(float(match[3]) - float(match[2])) > .25 for match in timings):
            raise ValueError("Ending picture and audio timestamps diverged")
        expected = f"MR64 campaign ending results score={finish['points']} treasure={rows[-1]['treasure']} hats={finish['hats']}"
        results = lines.index(expected, movie + 1)
        if not any(line.startswith("MR64 menu screen=10 selection=8 ") for line in lines[results + 1:]):
            raise ValueError("Missing final Halls map following earned results")
    return report


def check_cold_bonus(warm, cold, temple, access=None):
    root, room, total, bit, name = ("bonus1", "BOUNCE", 20, 1, "Temple") if temple else (
        "bonus4", "ANGLES", 107, 8, "Dragonfly")
    access = bit if access is None else access
    saved = re.findall(r"^MR64 pak saved slot=A generation=1 bytes=(\d+) pages=\d+ crc=([0-9a-f]{8})$",
                       warm.read_text(), re.MULTILINE)
    log = cold.read_text()
    loaded = re.findall(r"^MR64 pak loaded slot=A generation=1 bytes=(\d+) crc=([0-9a-f]{8})$",
                        log, re.MULTILINE)
    if len(saved) != 1 or loaded != saved or "MR64 pak saved " in log:
        raise ValueError("Cold replay must restore the earned note with its original size and CRC")
    markers = [f"MR64 campaign entered rom:/{root}/ room={room} ",
               f"MR64 cold {room} replay treasure=0/{total} hats=1 bonus={access:x} perfect={bit:x}",
               f"MR64 DONE ok cold earned perfect {name} bonus replay "]
    offset = log.index("MR64 pak loaded ")
    for marker in markers:
        offset = log.index(marker, offset) + len(marker)
    return dict(room=room, note_bytes=int(saved[0][0]), crc=saved[0][1], perfect=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    parser.add_argument("traces", type=Path, nargs="+", metavar="HOST_CSV")
    start = parser.add_mutually_exclusive_group()
    start.add_argument("--ending-start", choices=("rat", "monkey", "new", "boss-map"), help="start from a saved stage or New Game and reach the ending")
    start.add_argument("--circus-start", type=int, help="input index restored from the earned Circus note")
    start.add_argument("--earned-bonus", action="store_true", help="verify the earned Dragonfly Bonus Round 4 and map return")
    start.add_argument("--earned-temple-bonus", action="store_true", help="verify the earned Temple Bonus Round 1, map and Cat Caves save")
    parser.add_argument("--cold-log", type=Path, help="also match a fresh-process bonus replay to its earned Pak")
    args = parser.parse_args()
    result = check(args.log, args.traces, args.circus_start, args.ending_start, args.earned_bonus, args.earned_temple_bonus)
    if args.cold_log:
        if not (args.earned_bonus or args.earned_temple_bonus):
            parser.error("--cold-log requires an earned bonus route")
        access = None if args.earned_temple_bonus else dragonfly_bonus_access(args.traces[0])
        result["cold_replay"] = check_cold_bonus(args.log, args.cold_log, args.earned_temple_bonus, access)
    print(json.dumps(result, indent=2))
