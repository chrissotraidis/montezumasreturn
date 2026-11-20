#!/usr/bin/env python3
"""Write an isolated macOS ares v148 keyboard/audio profile for Temple."""
import argparse
from pathlib import Path

# ares v148's Quartz keyboard uses this device/group and ordered key IDs:
# https://github.com/ares-emulator/ares/blob/v148/ruby/input/keyboard/quartz.cpp
# https://github.com/ares-emulator/ares/blob/v148/nall/nall/hid.hpp
# These are input-format metadata, not game data or copied implementation.
KEYS = {"Up":92,"Down":93,"Left":94,"Right":95,"W":62,"S":58,
        "A":40,"D":43,"Space":98,"X":63,"Z":65,"Return":97,"Q":56,"E":44}
BINDINGS = {"L-Up":"Up","L-Down":"Down","L-Left":"Left","L-Right":"Right",
            "A":"Space","B":"X","Z":"Z","C-Up":"W","C-Down":"S",
            "C-Left":"A","C-Right":"D","Start":"Return","L":"Q","R":"E"}


def profile(folder: Path) -> str:
    folder=folder.resolve()
    # The audio driver name must exist in this ares build. CoreAudio silently
    # falls back to None in the installed v148; SDL is present and selected.
    lines=["General","  HomebrewMode: true","  NoFilePrompt: true","  AutoSaveMemory: true",
           "Video","  Driver: Metal","  Blocking: true",
           "Audio","  Driver: SDL","  Frequency: 48000","  Latency: 20","  Blocking: true",
           "Input","  Driver: Quartz","  Defocus: Pause",
           "Boot","  Fast: true","Paths",f"  Saves: {folder / 'saves'}/",
           f"  Screenshots: {folder / 'screenshots'}/",
           "Nintendo64","  ExpansionPak: true","  Input","    Controller.Port.1","      Gamepad"]
    lines.extend(f"        {control}: 0x1/0/{KEYS[key]};;" for control,key in BINDINGS.items())
    # Both the named directions and axis pair configuration use the same keys.
    for axis,lo,hi in (("X-Axis","Left","Right"),("Y-Axis","Up","Down")):
        lines.extend([f"        {axis}",f"          Lo: 0x1/0/{KEYS[lo]};;",
                      f"          Hi: 0x1/0/{KEYS[hi]};;"])
    return "\n".join(lines)+"\n"


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder",type=Path)
    args=parser.parse_args();folder=args.folder.resolve()
    folder.mkdir(parents=True,exist_ok=True)
    dest=folder/"settings.bml"
    if dest.exists():raise SystemExit(f"Existing profile preserved: {dest}")
    for name in ("saves","screenshots"):(folder/name).mkdir(exist_ok=True)
    dest.write_text(profile(folder))
    print(dest)


if __name__=="__main__":main()
