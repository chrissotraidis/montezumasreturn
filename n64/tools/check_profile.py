#!/usr/bin/env python3
"""Read measured N64 CPU, sampled coprocessor activity and arena high-water.

Busy-register counts are only timings when the emulator provides monotonic
counters. A completion fence bounds the queued RSP/RDP pipeline latency.
"""
import argparse
import json
import math
from pathlib import Path
import re


def numbers(line):
    return {key: int(value) for key, value in re.findall(r"(\w+)=(\d+)", line)}


def temple_intervals(log, timing, ticks):
    if ticks != 26525:
        return {"valid": False, "reason": "incomplete standalone Temple trace"}
    return profile_intervals(log, timing, ticks)


def profile_intervals(log, timing, ticks):
    """Measure successive 1,000-input windows and the tail through the final fence."""
    records = [numbers(line) for line in log.splitlines() if line.startswith("MR64 profile progress=")]
    expected = list(range(1000, ticks + 1, 1000))
    if ticks <= 0 or [r.get("progress") for r in records] != expected:
        return {"valid": False, "reason": "missing progress records"}
    has_presented = ["presented" in row for row in records]
    if any(has_presented) and not all(has_presented):
        return {"valid": False, "reason": "missing presentation count"}
    counter = "presented" if records and all(has_presented) else "frames"
    if any(row.get(counter, 0) > row.get("frames", 0) for row in records):
        return {"valid": False, "reason": "presentation count exceeds submitted frames"}
    previous_tick = previous_frames = previous_us = 0
    windows = []
    if records and records[-1]["progress"] == ticks:
        last = records.pop()
        if last["elapsed_us"] > timing["elapsed_us"] or last["frames"] != timing["frames"]:
            return {"valid": False, "reason": "terminal progress differs from final fence"}
    for row in [*records, {"progress": ticks, counter: timing["frames"], "elapsed_us": timing["elapsed_us"]}]:
        frames = row.get(counter, 0) - previous_frames
        elapsed = row.get("elapsed_us", 0) - previous_us
        if frames < 1 or elapsed < 1:
            return {"valid": False, "reason": "invalid frame or clock counter"}
        windows.append(dict(start_tick=previous_tick, end_tick=row["progress"], frames=frames,
                            elapsed_us=elapsed, fps=frames * 1_000_000 / elapsed))
        previous_tick, previous_frames, previous_us = row["progress"], row[counter], row["elapsed_us"]
    return dict(valid=True, frame_counter=counter, windows=windows, slowest=min(windows, key=lambda window: window["fps"]),
                below_30=sum(window["fps"] < 30 for window in windows))


def check(path, completion='ok Temple complete', *, drain_prefix=False, circus_alternate=False, temple_pacing=False):
    log=path.read_text()
    sections={}
    for name, fields in re.findall(r"MR64 profile section=(\w+) (.+)",log):
        record=numbers(fields)
        record["average_us"]=record["total_us"]/record["count"] if record["count"] else 0
        sections[name]=record
    timing=numbers(re.search(r"MR64 profile elapsed_us=.+",log)[0])
    memory=numbers(re.search(r"MR64 memory .+",log)[0])
    counter=numbers(re.search(r"MR64 profile dp_busy_counter_valid=.+",log)[0])
    observer_match=re.search(r"MR64 heap_observer footprint=(\w+) used=(\w+)",log)
    observer=dict(footprint=observer_match[1] if observer_match else 'allocation',
                  used=observer_match[2] if observer_match else 'allocation_and_frame',
                  legacy_inferred=observer_match is None)
    schema_match=re.search(r"MR64 profile schema=(\d+) sections=(\d+)",log)
    schema=int(schema_match[1]) if schema_match else 1
    required={"player","events","actors","campaign","animation","effects","music","draw",
              "display","scene","hud","draw_audio","completion_fence","idle_audio"}
    if schema==2:
        required.update(("particles","factories"))
    seconds=timing["elapsed_us"]/1e6
    match=re.search(r"MR64 profile pipeline=.+",log)
    presentation=numbers(match[0]) if match else None
    timing["fps"]=(presentation["presented"] if presentation else timing["frames"])/seconds
    timing["rsp_active_estimate_us"]=timing["elapsed_us"]*timing["rsp_active"]/timing["samples"]
    timing["rdp_status_active_estimate_us"]=timing["elapsed_us"]*timing["rdp_active"]/timing["samples"]
    timing["rdp_busy_counter_valid"]=bool(counter["dp_busy_counter_valid"])
    timing["sampling_resolution_us"]=1000
    # A counter that switches 0/1 cannot be reported as cumulative busy time.
    timing["rdp_busy_time_us"]=(timing["dp_busy"]/62.5 if timing["rdp_busy_counter_valid"] else None)
    checks=dict(profile_schema=schema in (1,2) and (schema_match is None or int(schema_match[2])==len(required)),
                complete=f"MR64 DONE {completion}" in log,
                frames=timing["frames"]>(1200 if drain_prefix else 12000),
                frame_rate=timing["fps"]>=30,
                sampling=timing["samples"]>(40000 if drain_prefix else 100000) and timing["max_gap_us"]<5000,
                rsp_activity=0<timing["rsp_active"]<timing["samples"],
                memory=0<memory["footprint_peak"]<=memory["ram"]==8388608,
                memory_observer_scope=observer['footprint']=='allocation' and
                    observer['used'] in ('frame','allocation_and_frame'),
                cpu_sections=set(sections)==required and all(s["count"]>0 for s in sections.values()))
    if circus_alternate:
        # The complete FLINGYX oracle has 3,456 controller steps and
        # 64.151634 stage seconds. Require at least 30 presented frames
        # per stage second and a 1 kHz sample stream within clock tolerance.
        stage_seconds = 64.151634
        minimum_presented = math.ceil(30 * stage_seconds)
        minimum_samples = math.ceil(990 * stage_seconds)
        checks["alternate_route"] = (
            completion == "ok alternate Circus exit" and
            sections.get("player", {}).get("count") == 3456 and
            "MR64 campaign ticks=3456 score=5000 complete=1 " in log)
        checks["frames"] = presentation is not None and presentation["presented"] >= minimum_presented
        sample_rate = timing["samples"] / seconds
        timing["samples_per_second"] = sample_rate
        checks["sampling"] = (timing["samples"] >= minimum_samples and 990 <= sample_rate <= 1010
                              and timing["max_gap_us"] < 5000)
    if presentation:
        checks["completed_frames"]=(presentation["pipeline"]==1 and
            presentation["presented"]==presentation["submitted"]==timing["frames"] and
            sections["completion_fence"]["count"]==presentation["presented"])
        checks["retained_capture_waits"]=presentation["capture_waits"]==4
    if temple_pacing:
        intervals = temple_intervals(log, timing, sections.get("player", {}).get("count", 0))
        timing["intervals"] = intervals
        checks["temple_interval_rate"] = (completion == "ok Temple complete" and presentation is not None and
                                         intervals["valid"] and intervals["frame_counter"] == "presented" and
                                         intervals["below_30"] == 0)
    return dict(passed=all(checks.values()),schema=schema,checks=checks,timing=timing,memory=memory,presentation=presentation,
                sections=sections,counter=counter,memory_observer=observer,
                rdp_fence_is_pipeline_upper_bound=True,
                coprocessor_activity_is_sampled=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log",type=Path)
    parser.add_argument('--completion',default='ok Temple complete')
    short_route=parser.add_mutually_exclusive_group()
    short_route.add_argument("--circus-alternate", action="store_true",
                             help="check the complete 64.15-second alternate Circus recording")
    short_route.add_argument("--dragonfly-drain-prefix", action="store_true",
                        help="require 1,200 frames and 40,000 samples for the 41-second swim")
    short_route.add_argument("--temple-pacing", action="store_true",
                             help="require at least 30 fps in every measured standalone Temple interval")
    args=parser.parse_args()
    result=check(args.log,args.completion,drain_prefix=args.dragonfly_drain_prefix,
                 circus_alternate=args.circus_alternate,temple_pacing=args.temple_pacing)
    print(json.dumps(result,indent=2))
    raise SystemExit(0 if result["passed"] else 1)
