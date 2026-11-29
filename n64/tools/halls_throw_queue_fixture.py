"""Extract original queue arrivals and independently observed animation releases."""
import argparse
import csv
from pathlib import Path

from check_halls_throw_frames import compare


def prepare(disc, layout, entities, output):
    proof = compare(disc, layout, entities)
    programs = [proof["programs"][f"throw{i}"] for i in range(3)]
    births = {tick - 1: name for tick, name in proof["births"]}
    expected = set(births)
    read = write = 0
    previous_clip, previous_frame = "", -1
    rows = bytearray()
    with entities.open(newline="") as stream:
        for row in csv.DictReader(stream):
            if row["id"].upper() != "MBOSS" or row["active"] != "1" or row["home_room"] != proof["room"]:
                continue
            tick = int(row["tick"])
            new_read, new_write = int(row["throw_read"]), int(row["throw_write"])
            pending = [int(x) for x in row["throw_pending"].split(":") if x]
            if len(pending) != (new_write-new_read) % 6 or any(x not in range(3) for x in pending):
                raise ValueError(f"Invalid queue at tick {tick}")
            added = (new_write-write) % 6
            if added > len(pending):
                raise ValueError(f"Unobserved request at tick {tick}")
            clip, frame = row["current_clip"].upper(), float(row["clip_frame"] or 0)
            crossed = any(p["clip"] == clip and p["frame"] <= frame and
                          (previous_clip != clip or previous_frame < p["frame"]) for p in programs)
            selected = int(row["throw_selected"])
            if crossed:
                if (selected not in range(3) or programs[selected]["product"] != births.get(tick)
                        or programs[selected]["clip"] != clip or int(row["throw_phase"]) != 5):
                    raise ValueError(f"Wrong selected throw at release tick {tick}")
                expected.remove(tick)
            if (new_read-read) % 6 != int(crossed):
                raise ValueError(f"Queue advanced away from release at tick {tick}")
            # Supply arrivals and the independent clip crossing to the portable
            # controller. Native cursors and all five pending slots are its oracle.
            arrivals = pending[len(pending)-added:]
            rows.extend((len(arrivals), *arrivals, *([255]*(5-added)),
                         selected if crossed else 255, new_read, new_write,
                         *pending, *([255]*(5-len(pending)))))
            read, write = new_read, new_write
            previous_clip, previous_frame = clip, frame
    if expected:
        raise ValueError(f"Unmatched projectile births {expected}")
    output.write_bytes(b"MR64TQ01"+rows)
    print(f"{layout}: {len(rows)//14} active boss states, {len(births)} released requests")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("disc", type=Path)
    parser.add_argument("layout", choices=("WOOD","WOODX"))
    parser.add_argument("entities", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    prepare(args.disc, args.layout, args.entities, args.output)
