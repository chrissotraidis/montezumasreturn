#!/usr/bin/env python3
"""Extract four explicitly labeled actual AI-buffer/framebuffer proof windows."""
import argparse
import json
from pathlib import Path
import re
from audio_log import extract
from cat_opening_reference import cat_opening_reference, halls_opening_reference


def captures(log,out,names=("opening","enemy","boss","exit"),cat_reference=None,halls_reference=None):
    text=log.read_text()
    out.mkdir(parents=True,exist_ok=True)
    result=[]
    reference = None
    if cat_reference:
        entrance, landing = "SEEYA", "DWAYZ"
        reference = cat_opening_reference(*cat_reference)
    if halls_reference:
        entrance, landing = "DROPIN", "WSTART"
        reference = halls_opening_reference(*halls_reference)
        names = ("opening", "east_cube", "north_cube", "boss_key")
    if reference:
        first = re.search(r"^MR64C 1 (.+)$", text, re.M)
        if (not first or first[1].split()[5:6] != [entrance]
                or not re.search(rf"^MR64C \d+ .* {landing} ", text, re.M)):
            raise ValueError(f"native reference requires the normal {entrance} fall into {landing}")
    blocks=re.findall(r"MR64AV BEGIN (\w+) ([^\n]+)\n(.*?)MR64AV END \1",text,re.S)
    if tuple(name for name,_,_ in blocks)!=names:
        raise ValueError("missing or reordered AV windows")
    for name,fields,body in blocks:
        metadata=dict(re.findall(r"(\w+)=([\d.]+)",fields))
        pcm_log=out/f"{name}-pcm.log"
        pcm_log.write_text(body)
        waveform=extract(pcm_log,out/f"{name}.wav")
        pcm_log.unlink()
        source=log.parent/f"frame-{metadata['frame']}.png"
        silent = bool(reference and name == "opening")
        if silent and any(float(metadata[field]) != value for field, value in
                          (("tick", 1), ("stage", 0), ("frame", 0), ("audio_start", 0))):
            raise ValueError("silent opening must start with the first gameplay frame and audio sample")
        if not source.is_file() or waveform["frames"]!=64000 or (silent and abs(waveform["seconds"] - 2) > .005) or (waveform["peak"]==0)!=silent or waveform["clipped"]:
            raise ValueError(f"invalid {name} capture")
        (out/f"{name}.png").write_bytes(source.read_bytes())
        result.append(dict(name=name,metadata=metadata,audio=waveform))
    report=dict(passed=True,actual_ai_samples=True,actual_completed_framebuffers=True,
                continuous_video_claimed=False,windows=result)
    if reference:
        report["native_cat_opening" if cat_reference else "native_halls_opening"] = reference
    return report


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log",type=Path);parser.add_argument("out",type=Path)
    windows=parser.add_mutually_exclusive_group()
    windows.add_argument("--temple-hud",dest="names",action="store_const",
                         const=("opening","treasure","low_health","checkpoint"))
    windows.add_argument("--treasure-burst",dest="names",action="store_const",
                         const=("opening","second_pickup","fifth_pickup","total"))
    windows.add_argument("--swim-hud",dest="names",action="store_const",
                         const=("opening","swimming","depleted","surfaced"))
    windows.add_argument("--alternate-exit", dest="names", action="store_const",
                         const=("opening","quarter","half","approach"))
    windows.add_argument("--circus-shaft",dest="names",action="store_const",
                         const=("opening","west_gong","elevator","thwack"))
    windows.add_argument("--circus-alternate",dest="names",action="store_const",
                         const=("opening","first_hammer","last_hammer","exit"))
    windows.add_argument("--halls-finish",dest="names",action="store_const",
                         const=("landing","east_cube","north_cube","boss_key"))
    windows.add_argument("--circus-finish",dest="names",action="store_const",
                         const=("opening","west_key","hammer","exit"))
    windows.add_argument("--circus-arena",dest="names",action="store_const",
                         const=("opening","west_key","blocks","arena"))
    windows.add_argument("--circus-west-key",dest="names",action="store_const",
                         const=("opening","west_gong","elevator","west_key"))
    windows.add_argument("--monkey-socket",dest="names",action="store_const",
                         const=("opening","far_shore","arrow","socket"))
    windows.add_argument("--rat-exit",dest="names",action="store_const",
                         const=("opening","placement_key","boss_hit","award"))
    windows.add_argument("--cat-opening-reference", type=Path, nargs=2, metavar=("QUIET_RUN", "LANDED_RUN"),
                         help="require verified retail silence in the opening and audible later windows")
    windows.add_argument("--halls-opening-reference", type=Path, nargs=2, metavar=("QUIET_RUN", "LANDED_RUN"),
                         help="check the DROPIN fall against original Halls audio")
    parser.set_defaults(names=("opening","enemy","boss","exit"))
    args=parser.parse_args()
    result=captures(args.log,args.out,args.names,args.cat_opening_reference,args.halls_opening_reference)
    print(json.dumps(result,indent=2))
