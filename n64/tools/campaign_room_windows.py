"""Find continuous room visits in ordinary campaign traces for temple_ac_pacing.sh."""
import argparse
import csv
import itertools
import json
from pathlib import Path
import struct


def room_windows(level, stage, traces):
    data = level.read_bytes()
    if data[:8] not in (b"MR64LV04", b"MR64LV05"):
        raise ValueError("expected the converted LV04 or LV05 room index")
    rooms, textures = struct.unpack_from(">HH", data, 8)
    result = {}
    for i in range(rooms):
        offset = 12 + 12 * textures + 108 * i
        name = data[offset:offset + 8].rstrip(b"\0").decode()
        result[name] = None
    for trace in traces:
        with trace.open(newline="") as stream:
            next_tick = 1
            for name, visit in itertools.groupby(csv.DictReader(stream), key=lambda row: row["room"]):
                first = next(visit)
                if first["level"] != stage or name not in result:
                    raise ValueError(f"unexpected stage or room {first['level']}/{name} in {trace}")
                start = int(first["tick"])
                if start != next_tick:
                    raise ValueError(f"nonconsecutive ticks in {trace}")
                length = 1
                for row in visit:
                    if row["level"] != stage or int(row["tick"]) != start + length:
                        raise ValueError(f"nonconsecutive ticks in {trace}")
                    length += 1
                next_tick = start + length
                # Leave room on both sides of the warm and measured intervals.
                count = min(1152, 2 * ((length - 12) // 2))
                if count >= 8 and (result[name] is None or count > result[name]["count"]):
                    result[name] = dict(trace=str(trace), tick=start + 8, count=count)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("level", type=Path)
    parser.add_argument("stage")
    parser.add_argument("traces", nargs="+", type=Path)
    args = parser.parse_args()
    print(json.dumps(room_windows(args.level, args.stage, args.traces), indent=2))
