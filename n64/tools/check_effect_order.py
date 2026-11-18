#!/usr/bin/env python3
"""Check route pickup sounds against host pickups and converted descriptors.

This validates portable gameplay-to-audio bindings. Native campaign order
is checked separately; no native audio-event trace is assumed here.
"""
import argparse
from collections import Counter
import json
from pathlib import Path
import re


def check(assets, host_log, rom_log):
    metadata=json.loads((assets / "effects.json").read_text())
    binding={event:cue for event,cue,kind,_ in metadata["object_bindings"] if kind==1}
    expected=[]; missing=[]
    for tick,event in re.findall(r"MR64 pickup tick=(\d+) event=(\d+)",host_log.read_text()):
        event=int(event)
        if event not in binding:
            missing.append(event)
        else:
            # Host logs the observed result on the next loop iteration;
            # the ROM emits the cue immediately after its producing tick.
            expected.append((int(tick)-1,event,binding[event]))
    log=rom_log.read_text().rsplit("MR64 effects reset",1)[-1]
    actual=[tuple(map(int, row)) for row in re.findall(
        r"MR64 sfx tick=(\d+) reason=pickup owner=(\d+) cue=(\d+)",log)]
    reasons=Counter(re.findall(r"MR64 sfx tick=\d+ reason=(\w+)",log))
    required=("jump","land","strike","impact","hurt","step","rope","pickup",
              "animation","object","factory","regeneration")
    coverage=all(reasons[k]>0 for k in required)
    return dict(passed=bool(expected) and expected==actual and not missing and coverage,
                portable_binding_check=True,native_audio_order_claimed=False,
                expected_pickups=len(expected),actual_pickups=len(actual),
                matching=expected==actual,missing_bindings=missing,reasons=dict(reasons),
                coverage=coverage)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("assets",type=Path);parser.add_argument("host_log",type=Path)
    parser.add_argument("rom_log",type=Path)
    args=parser.parse_args()
    report=check(args.assets,args.host_log,args.rom_log)
    print(json.dumps(report,indent=2))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
