#!/usr/bin/env python3
"""Check the actual N64 control probe's downward CANNY/FUNNEL view."""
import argparse
import json
from pathlib import Path
import re
from PIL import Image


def check(folder):
    line=re.search(r"MR64 control_view frame=226 eye=([^ ]+) yaw=([^ ]+) pitch=([^ ]+) room=(\w+) paused=(\d)",
                   (folder/'log.txt').read_text())
    checks={'pose_recorded':line is not None}
    pose=None
    if line:
        pose=[*map(float,line[1].split(',')),float(line[2]),float(line[3])]
        expected=(-13.937843323,66.867347717,228.565795898,2.857708216,-1.570796371)
        checks['same_reproduced_pose']=all(abs(a-b)<.00005 for a,b in zip(pose,expected))
        checks['canny_unpaused']=line[4]=='CANNY' and line[5]=='0'
    image=Image.open(folder/'frame-226.png').convert('RGB')
    checks['frame_dimensions']=image.size==(320,240)
    # Source mesh rays hit CANNY or FUNNEL throughout this scene region.
    # The old horizontal cull leaves 5,417 black clear pixels here.
    scene=image.crop((0,35,320,220))
    pixels=scene.tobytes()
    clear=sum(pixels[i:i+3]==b'\0\0\0' for i in range(0,len(pixels),3))
    checks['no_missing_room_pixels']=clear==0
    return dict(passed=all(checks.values()),checks=checks,pose=pose,
                clear_pixels=clear,scene_pixels=320*185,frame=226,
                scope='Actual control-probe pose; not full temporal visual fidelity')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    result=check(parser.parse_args().folder)
    print(json.dumps(result,indent=2))
    raise SystemExit(0 if result['passed'] else 1)
