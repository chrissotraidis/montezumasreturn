"""Check complete WATER room admission and the played normal or boss prefix."""
import argparse
from collections import defaultdict
import csv
import json
from pathlib import Path
import re


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check(mode, assets, native, host_log, mips_log, trace):
    manifest = json.loads((assets / "manifest.json").read_text())
    normal = mode in ("normal", "discs", "bridge")
    rooms = 36 if normal else 3
    require("diagnostic_scope" not in manifest and len(manifest["rooms"]) == rooms,
            "expected complete authored room list")
    factories = manifest["factories"]["factories"]
    require(len(factories) == 11 and not manifest["factories"]["deferred_visual_products"],
            "incomplete boss factory tree")
    with native.open(newline="") as stream:
        native_rooms = {row["room"] for row in csv.DictReader(stream)}
    with trace.open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    played = list(dict.fromkeys(row["room"] for row in rows))
    log = mips_log.read_text().splitlines()
    require(any("MR64 DONE ok direct level input prefix" in line for line in log), "incomplete MIPS input route")
    report = dict(rooms=rooms, factories=len(factories), played=played, trace_rows=len(rows))
    if normal:
        expected = ["WENTER", "HICHAIR", "DRAIN", "ARCH", "BREATH", "DOME", "ZING", "TOWRITE", "WRITE"]
        require(played == expected and set(played) <= native_rooms and rows[-1]["room"] == ("TOWRITE" if mode == "bridge" else "WRITE"),
                "failed to play the normal route to WRITE")
        require((rows[-1]["score"], rows[-1]["lives"], rows[-1]["deaths"]) == ("1000","3","0"),
                "unexpected normal score or lives")
        def particle_rows(lines, sample):
            return [line.rstrip() for line in lines if line.startswith(("MR64R ", "MR64P "))
                    and (not sample or (int(line.split()[1]) > 1 and int(line.split()[1]) % 30 == 1))]
        with host_log.open() as stream:
            reference = particle_rows(stream, True)
        actual = particle_rows(log, False)
        require(reference == actual and actual, "host/MIPS bubble clocks or trajectories differ")
        live = [line.split() for line in actual if line.startswith("MR64P ")]
        require({int(r[3]) for r in live} == set(range(5)), "missing an active emitter")
        report.update(particle_rows=len(actual), sampled_live_products=len(live))
        if mode in ("discs", "bridge"):
            stocks = [int(match[1]) for line in log
                      if (match := re.fullmatch(r"MR64 disc tick=\d+ stock=(\d+)", line))]
            require(stocks and list(dict.fromkeys(stocks)) == [0, 1, 2] and stocks[-1] == 2,
                    "both earned discs must remain in the cartridge inventory")
            require(any(r["room"] == "WRITE" and float(r["player_y"]) < -15.7 for r in rows),
                    "did not dive to the submerged WRITE disc")
            if mode == "discs":
                require(float(rows[-1]["player_y"]) > 5.15,
                        "did not return to the surface with both discs")
            report["earned_discs"] = stocks[-1]
    else:
        require(played == ["DROPITX","BMIKESX"] and set(played) <= native_rooms and rows[-1]["score"] == "2500",
                "boss approach or BIGMIKE score missing")
        carriers = defaultdict(list)
        pattern = re.compile(r"MR64 carrier tick=(\d+) event=(\d+) enabled=(\d+) active=(\d+) fraction=(\S+) xyz=(\S+)")
        for line in log:
            match = pattern.fullmatch(line)
            if match:
                tick, event, enabled, active, fraction, xyz = match.groups()
                carriers[event].append((int(tick),int(enabled),int(active),float(fraction),xyz))
        produced = [samples for samples in carriers.values() if any(r[1] for r in samples)]
        require(len(carriers)==3 and len(produced)==1, "unexpected number of enabled death lights")
        samples = produced[0]
        active = [r for r in samples if r[2]]
        require(samples[0][1:3]==(0,0) and active and 0 < active[0][3] <= 1
                and any(r[3]==0 for r in active) and len({r[4] for r in active})==1,
                "death light did not appear, fade and retain its position")
        report.update(first_active_tick=active[0][0], last_active_tick=active[-1][0],
                      light_position=active[0][4], sampled_fractions=sorted({r[3] for r in active}))
    return report


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode",choices=("normal","discs","bridge","boss"))
    for field in ("assets","native","host_log","mips_log","trace"):
        parser.add_argument(field,type=Path)
    print(json.dumps(check(**vars(parser.parse_args())),indent=2))
