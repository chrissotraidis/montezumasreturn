"""Compare the completed fixed-clock campaign stages against their independent host traces."""
import argparse
from collections import deque
import csv
import json
import re
from pathlib import Path


FIELDS = ("room", "player_x", "player_y", "player_z", "yaw", "stage_seconds", "health", "score", "lives", "treasure")


def earned_access(traces, owner):
    totals = (84, 88, 129, 60, 113, 99, 109, 84, 69)
    access = 1 << owner
    for stage, trace in enumerate(traces[:owner]):
        with Path(trace).open(newline="") as source:
            end, = deque(csv.DictReader(source), maxlen=1)
        if int(end["treasure"]) == totals[stage]:
            access |= 1 << stage
    return access


def check(log, traces, circus_start=None, ending_start=None, earned_bonus=False, earned_temple_bonus=False, earned_cat_bonus=False, earned_rat_bonus=False, earned_halls_bonus=False, earned_spikes_bonus=False, earned_monkey_bonus=False, earned_circus_bonus=False, earned_lair_bonus=False, all_bonuses=False):
    lines = log.read_text().splitlines()
    markers = [line for line in lines if line.startswith("MR64 campaign entered ")]
    skip = {}
    tour = ending_start == "boss-map"
    if all_bonuses:
        earned_bonus = True
        pairs = zip(("t1", "rec", "un", "water", "platter", "flingy", "t2", "christ", "wood"),
                    ("bonus1", "bonus2", "bonus3", "bonus4", "bonus5", "bonus6", "bonus7", "bonus9", "bonus8"))
        stages, entries = [], []
        for normal, bonus in pairs:
            stages.extend((normal, bonus))
            entries.append(normal)
            if normal == "wood":
                entries.append(normal)  # The ending restores the Halls results before the bonus offer.
            entries.extend((bonus, normal))
        masks = [(2 << stage) - 1 for stage in range(9)]
        history = [f"MR64 earned map stage={stage} access={mask} perfect={mask} best=100"
                   for stage, mask in enumerate(masks)]
        if [line for line in lines if line.startswith("MR64 earned map ")] != history:
            raise ValueError("Missing or out-of-order perfect bonus map history")
        if "MR64 saved bonus access=511 perfect=511 stage=8" not in lines:
            raise ValueError("Missing complete earned bonus save")
        movie = lines.index("MR64 campaign ending presented=1530")
        results = lines.index("MR64 campaign ending results score=71000 treasure=69 hats=1", movie + 1)
        lines.index(next(line for line in markers if "rom:/bonus8/" in line), results + 1)
        completion_marker = "DONE ok all nine earned bonuses perfect and map saved in Halls"
    elif earned_temple_bonus:
        earned_bonus = True
        stages = ("t1", "bonus1")
        entries = (*stages, "t1", "rec")
        completion_marker = "DONE ok earned Temple bonus perfect and map saved in Cat"
        if ("MR64 saved bonus access=1 perfect=1 stage=1" not in lines or
                not any(line.startswith("MR64 pak saved slot=A generation=1 ") for line in lines)):
            raise ValueError("Expected earned Temple bonus access and a new Cat Caves Pak note")
    elif earned_halls_bonus:
        earned_bonus = True
        stages = ("t1", "rec", "un", "water", "platter", "flingy", "t2", "christ", "wood", "bonus8")
        entries = (*stages[:-1], "wood", "bonus8", "wood")
        access = earned_access(traces, 8)
        completion_marker = "DONE ok earned Halls bonus perfect and map saved in Halls"
        movie = lines.index("MR64 campaign ending presented=1530")
        results = lines.index("MR64 campaign ending results score=71000 treasure=69 hats=1", movie + 1)
        lines.index(next(line for line in markers if "rom:/bonus8/" in line), results + 1)
        if f"MR64 saved bonus access={access} perfect=256 stage=8" not in lines:
            raise ValueError("Missing earned Halls bonus access and perfect result")
    elif earned_monkey_bonus:
        earned_bonus = True
        stages = ("t1", "rec", "un", "water", "platter", "bonus5")
        entries = (*stages, "platter", "flingy")
        access = earned_access(traces, 4)
        completion_marker = "DONE ok earned Monkey bonus perfect and map saved in Circus"
        if f"MR64 saved bonus access={access} perfect=16 stage=5" not in lines:
            raise ValueError("Missing earned Monkey bonus access and perfect result")
    elif earned_lair_bonus:
        earned_bonus = True
        stages = ("t1", "rec", "un", "bonus3")
        entries = (*stages, "un", "water")
        access = earned_access(traces, 2)
        completion_marker = "DONE ok earned Lair bonus perfect and map saved in Dragonfly"
        if f"MR64 saved bonus access={access} perfect=4 stage=3" not in lines:
            raise ValueError("Missing earned Lair bonus access and perfect result")
    elif earned_circus_bonus:
        earned_bonus = True
        stages = ("t1", "rec", "un", "water", "platter", "flingy", "bonus6")
        entries = (*stages, "flingy", "t2")
        access = earned_access(traces, 5)
        completion_marker = "DONE ok earned Circus bonus perfect and map saved in Spikes"
        if f"MR64 saved bonus access={access} perfect=32 stage=6" not in lines:
            raise ValueError("Missing earned Circus bonus access and perfect result")
    elif earned_spikes_bonus:
        earned_bonus = True
        stages = ("t1", "rec", "un", "water", "platter", "flingy", "t2", "bonus7")
        entries = (*stages, "t2", "christ")
        access = earned_access(traces, 6)
        completion_marker = "DONE ok earned Spikes bonus perfect and map saved in Rat"
        if f"MR64 saved bonus access={access} perfect=64 stage=7" not in lines:
            raise ValueError("Missing earned Spikes bonus access and perfect result")
    elif earned_rat_bonus:
        earned_bonus = True
        stages = ("t1", "rec", "un", "water", "platter", "flingy", "t2", "christ", "bonus9")
        entries = (*stages, "christ", "wood")
        access = earned_access(traces, 7)
        completion_marker = "DONE ok earned Rat bonus perfect and map saved in Halls"
        if (f"MR64 saved bonus access={access} perfect=128 stage=8" not in lines or
                not any(line.startswith("MR64 pak saved slot=A generation=1 ") for line in lines)):
            raise ValueError("Expected earned Rat bonus access and a new Halls Pak note")
    elif earned_cat_bonus:
        earned_bonus = True
        stages = ("t1", "rec", "bonus2")
        entries = (*stages, "rec", "un")
        access = earned_access(traces, 1)
        completion_marker = "DONE ok earned Cat bonus perfect and map saved in Lair"
        if (f"MR64 saved bonus access={access} perfect=2 stage=2" not in lines or
                not any(line.startswith("MR64 pak saved slot=A generation=1 ") for line in lines)):
            raise ValueError("Expected earned Cat bonus access and a new Lair Pak note")
    elif earned_bonus:
        stages = ("t1", "rec", "un", "water", "bonus4")
        saved_bonus = any(line.startswith("MR64 DONE ok earned Dragonfly bonus perfect and map saved in Monkey ") for line in lines)
        entries = (*stages, "water", "platter") if saved_bonus else (*stages, "water")
        access = earned_access(traces, 3)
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
        # Re-entering the currently selected Halls from its final map restarts
        # that stage in place before saving to the Pak.
        expected_starts = 2 if earned_halls_bonus or all_bonuses else 1
        if len(traces) != len(stages) or lines.count("MR64 menu new_game stage=0.000000 score=0") != expected_starts:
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


def check_cold_bonus(warm, cold, temple, access=None, cat=False, rat=False, halls=False, spikes=False, monkey=False, circus=False, lair=False, all_bonuses=False):
    root, room, total, bit, name = ("bonus1", "BOUNCE", 20, 1, "Temple") if temple else (
        "bonus4", "ANGLES", 107, 8, "Dragonfly")
    if cat:
        root, room, total, bit, name = "bonus2", "WHIRL", 82, 2, "Cat"
    if rat:
        root, room, total, bit, name = "bonus9", "GEMBOX", 30, 128, "Rat"
    if lair:
        root, room, total, bit, name = "bonus3", "TRAP", 58, 4, "Lair"
    if circus:
        root, room, total, bit, name = "bonus6", "BONUS8", 58, 32, "Circus"
    if monkey:
        root, room, total, bit, name = "bonus5", "TOP", 29, 16, "Monkey"
    if spikes:
        root, room, total, bit, name = "bonus7", "FLIPPER", 32, 64, "Spikes"
    if halls or all_bonuses:
        root, room, total, bit, name = "bonus8", "BA", 48, 256, "Halls"
    if all_bonuses:
        bit = access = 511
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
    if all_bonuses:
        markers.insert(0, "MR64 cold perfect percent=100 stages=9")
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
    start.add_argument("--all-bonuses", action="store_true", help="verify nine perfect stages and their nine earned bonuses from one New Game")
    start.add_argument("--earned-bonus", action="store_true", help="verify the earned Dragonfly Bonus Round 4 and map return")
    start.add_argument("--earned-temple-bonus", action="store_true", help="verify the earned Temple Bonus Round 1, map and Cat Caves save")
    start.add_argument("--earned-cat-bonus", action="store_true", help="verify earned Bonus Round 2 and the Lair save")
    start.add_argument("--earned-rat-bonus", action="store_true", help="verify earned Bonus Round 8 and the Halls save")
    start.add_argument("--earned-halls-bonus", action="store_true", help="verify the Halls ending, earned ROLLERS bonus and saved result")
    start.add_argument("--earned-lair-bonus", action="store_true", help="verify the earned TRAP bonus and Dragonfly save")
    start.add_argument("--earned-circus-bonus", action="store_true", help="verify the earned two-level bonus and Spikes save")
    start.add_argument("--earned-monkey-bonus", action="store_true", help="verify the earned block bonus and Circus save")
    start.add_argument("--earned-spikes-bonus", action="store_true", help="verify the earned FLIPPER bonus and Rat Race save")
    parser.add_argument("--cold-log", type=Path, help="also match a fresh-process bonus replay to its earned Pak")
    args = parser.parse_args()
    result = check(args.log, args.traces, args.circus_start, args.ending_start, args.earned_bonus, args.earned_temple_bonus, args.earned_cat_bonus, args.earned_rat_bonus, args.earned_halls_bonus, args.earned_spikes_bonus, args.earned_monkey_bonus, args.earned_circus_bonus, args.earned_lair_bonus, args.all_bonuses)
    if args.cold_log:
        if not (args.all_bonuses or args.earned_bonus or args.earned_temple_bonus or args.earned_cat_bonus or args.earned_rat_bonus or args.earned_halls_bonus or args.earned_spikes_bonus or args.earned_monkey_bonus or args.earned_circus_bonus or args.earned_lair_bonus):
            parser.error("--cold-log requires an earned bonus route")
        access = None if args.earned_temple_bonus or args.all_bonuses else earned_access(args.traces, 2 if args.earned_lair_bonus else 5 if args.earned_circus_bonus else 4 if args.earned_monkey_bonus else 6 if args.earned_spikes_bonus else 8 if args.earned_halls_bonus else 7 if args.earned_rat_bonus else 1 if args.earned_cat_bonus else 3)
        result["cold_replay"] = check_cold_bonus(args.log, args.cold_log, args.earned_temple_bonus, access, args.earned_cat_bonus, args.earned_rat_bonus, args.earned_halls_bonus, args.earned_spikes_bonus, args.earned_monkey_bonus, args.earned_circus_bonus, args.earned_lair_bonus, args.all_bonuses)
    print(json.dumps(result, indent=2))
