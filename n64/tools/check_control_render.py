#!/usr/bin/env python3
"""Check the actual N64 control probe's downward CANNY/FUNNEL view."""
import argparse
import json
from pathlib import Path
import re
from PIL import Image


POSES = {
    226: (-13.937843323,66.867347717,228.565795898,2.857708216,-1.570796371),
    251: (-16.295383453,48.603675842,225.358718872,2.857708216,-.676069200),
    252: (-16.426931381,47.829711914,225.174026489,2.857708216,-.776599586),
}


def check(folder):
    log = (folder / 'log.txt').read_text()
    views = []
    for frame, expected in POSES.items():
        line = re.search(rf"MR64 control_view frame={frame} eye=([^ ]+) yaw=([^ ]+) pitch=([^ ]+) room=(\w+) paused=(\d)", log)
        checks = {'pose_recorded': line is not None}
        pose = None
        if line:
            pose = [*map(float,line[1].split(',')),float(line[2]),float(line[3])]
            checks['same_reproduced_pose'] = all(abs(a-b)<.00005 for a,b in zip(pose,expected))
            checks['canny_unpaused'] = line[4]=='CANNY' and line[5]=='0'
        path = folder / f'frame-{frame}.png'
        checks['capture_present'] = path.is_file()
        clear = None
        if path.is_file():
            image = Image.open(path).convert('RGB')
            checks['frame_dimensions'] = image.size==(320,240)
            # Source mesh rays hit CANNY or FUNNEL throughout this region.
            # Frames 251/252 catch the transient seam missed by frame 226.
            scene = image.crop((0,35,320,220))
            pixels = scene.tobytes()
            clear = sum(pixels[i:i+3]==b'\0\0\0' for i in range(0,len(pixels),3))
            checks['no_missing_room_pixels'] = clear==0
        views.append(dict(passed=all(checks.values()),checks=checks,pose=pose,
                          clear_pixels=clear,scene_pixels=320*185,frame=frame))
    return dict(passed=all(view['passed'] for view in views),views=views,
                scope='Three actual control-probe poses; not full temporal visual fidelity')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    result=check(parser.parse_args().folder)
    print(json.dumps(result,indent=2))
    raise SystemExit(0 if result['passed'] else 1)
