#!/usr/bin/env python3
"""Check route pickup sounds against host pickups and converted descriptors.

This validates portable gameplay-to-audio bindings. Native campaign order
is checked separately; no native audio-event trace is assumed here.
"""
import argparse
from collections import Counter
from itertools import zip_longest
import json
from pathlib import Path
import re
import struct


def cue_settings(assets, metadata):
    data = (assets / "effects.bin").read_bytes()
    if data[:8] != b"MR64FX02":
        raise ValueError("invalid effect descriptor header")
    samples, cues = struct.unpack_from(">2H", data, 8)
    if samples != len(metadata["samples"]) or cues != metadata["descriptors"]:
        raise ValueError("effect metadata counts disagree")
    result = []
    for i in range(cues):
        sample, flags, volume, pitch, *_ = struct.unpack_from(">2H6f", data, 24 + 16*samples + 28*i)
        if sample >= samples:
            raise ValueError("invalid effect sample index")
        start = 24 + 16*sample
        name = data[start:start+16].rstrip(b"\0").decode("ascii")
        if name != metadata["samples"][sample]["name"]:
            raise ValueError("effect sample name differs from the conversion record")
        # Non-spatial voices have equal gains. XMI rendering already applies
        # the platform headroom; WAV voices apply it at playback.
        centered_gain = None
        if flags & 1:
            headroom = 1.0 if name.endswith(".XMI") else 0.125
            centered_gain = f"{min(1.0, volume) * headroom:.5f}"
        result.append((name, f"{pitch:.4f}", centered_gain))
    return result


def check(assets, host_log, rom_log, campaign_stage=None, inputs=None, reference_rom_log=None):
    metadata=json.loads((assets / "effects.json").read_text())
    settings = cue_settings(assets, metadata)
    binding={event:cue for event,cue,kind,_ in metadata["object_bindings"] if kind==1}
    expected=[]; missing=[]
    expected_gains = []
    for tick,event in re.findall(r"MR64 pickup tick=(\d+) event=(\d+)",host_log.read_text()):
        event=int(event)
        if event not in binding:
            missing.append(event)
        else:
            # Host logs the observed result on the next loop iteration;
            # the ROM emits the cue immediately after its producing tick.
            cue = binding[event]
            name, pitch, gain = settings[cue]
            expected.append((int(tick)-1, event, cue, name, pitch))
            expected_gains.append(gain)
    log = rom_log.read_text()
    if campaign_stage is not None:
        from check_music_order import stage_music_log
        log = stage_music_log(log, campaign_stage, inputs)
    else:
        log = log.rsplit("MR64 effects reset", 1)[-1]
    actual = []
    actual_gains = []
    for line in log.splitlines():
        if not line.startswith("MR64 sfx ") or " reason=pickup " not in line:
            continue
        match = re.fullmatch(r"MR64 sfx tick=(\d+) reason=pickup owner=(\d+) cue=(\d+) "
                             r"sample=(\S+) gain=([\d.]+),([\d.]+) pitch=([\d.]+)", line)
        if not match:
            raise ValueError("malformed pickup sound record")
        tick, event, cue, name, left, right, pitch = match.groups()
        actual_gains.append((left, right))
        actual.append((int(tick), int(event), int(cue), name, pitch))
    reasons=Counter(re.findall(r"MR64 sfx tick=\d+ reason=(\w+)",log))
    required=("jump","land","strike","impact","hurt","step","rope","pickup",
              "animation","object","factory","regeneration")
    coverage=all(reasons[k]>0 for k in required)
    gain_errors = [dict(tick=event[0], expected=gain, actual=observed)
                   for event, gain, observed in zip(expected, expected_gains, actual_gains)
                   if gain is not None and observed != (gain, gain)]
    pickups_match = bool(expected) and expected == actual and not missing and not gain_errors
    first_difference = next((dict(expected=e, actual=a) for e, a in zip_longest(expected, actual) if e != a), None)
    report = dict(first_difference=first_difference, passed=pickups_match and (campaign_stage is not None or coverage),
                pickup_bindings_passed=pickups_match, centered_gains=sum(g is not None for g in expected_gains),
                first_gain_difference=next(iter(gain_errors), None),
                portable_binding_check=True,native_audio_order_claimed=False,
                expected_pickups=len(expected),actual_pickups=len(actual),
                matching=expected==actual,missing_bindings=missing,reasons=dict(reasons),
                coverage=coverage)

    if reference_rom_log is not None:
        if campaign_stage is None:
            raise ValueError("a reference cartridge comparison requires a campaign stage")
        reference = stage_music_log(reference_rom_log.read_text(), campaign_stage, inputs)
        prefix = "MR64 sfx tick="
        prior = [line for line in reference.splitlines() if line.startswith(prefix)]
        current = [line for line in log.splitlines() if line.startswith(prefix)]
        mismatch = next((dict(request=i, reference=a, candidate=b)
                         for i, (a, b) in enumerate(zip_longest(prior, current), 1) if a != b), None)
        report["cartridge_requests"] = dict(reference=len(prior), candidate=len(current),
                                            first_difference=mismatch)
        report["passed"] = report["passed"] and bool(prior) and mismatch is None
    return report


def main():
    from check_chain_audio import STAGES
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("assets",type=Path);parser.add_argument("host_log",type=Path)
    parser.add_argument("rom_log",type=Path)
    parser.add_argument("--campaign-stage", choices=STAGES, help="select one normal stage from an assembled campaign log")
    parser.add_argument("--inputs", type=int, help="final input number of the selected route")
    parser.add_argument("--reference-rom-log", type=Path, help="compare every logged effect request with the same route on another cartridge run")
    args=parser.parse_args()
    if (args.campaign_stage is None) != (args.inputs is None):
        parser.error("supply --campaign-stage and --inputs together")
    if args.reference_rom_log and args.campaign_stage is None:
        parser.error("--reference-rom-log requires --campaign-stage and --inputs")
    report=check(args.assets,args.host_log,args.rom_log,args.campaign_stage,args.inputs,args.reference_rom_log)
    print(json.dumps(report,indent=2))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
