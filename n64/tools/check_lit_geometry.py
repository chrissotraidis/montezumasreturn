#!/usr/bin/env python3
"""Check the fourteen captured views of the synthetic lit-geometry N64 component."""
import argparse
import json
from pathlib import Path
from PIL import Image


def check(directory):
    shots={frame:Image.open(directory/f'frame-{frame}.png').convert('RGB') for frame in (0,1,2,11,12,13,14,15,16,17,18,19,20,21)}
    pixels={}
    for frame,image in shots.items():
        data=image.tobytes()
        pixels[frame]=list(zip(data[0::3],data[1::3],data[2::3]))
    result={}
    masks={}
    for frame,image in shots.items():
        width,height=image.size
        colors=pixels[frame];background=colors[0]
        mask=[i for i,p in enumerate(colors) if p!=background];masks[frame]=mask
        if not mask:
            result[str(frame)]={
            'mean_rgb':[0,0,0],'visible_pixels':0,'bbox':None,'brightness_center_x':None,'changed_vs_center':len(colors)}
            continue
        energy=sum(colors[i][0] for i in mask)
        result[str(frame)]={
            'mean_rgb':[sum(colors[i][k] for i in mask)/len(mask) for k in range(3)],
            'visible_pixels':len(mask),
            'bbox':[min(i%width for i in mask),min(i//width for i in mask),max(i%width for i in mask),max(i//width for i in mask)],
            'brightness_center_x':sum((i%width)*colors[i][0] for i in mask)/energy if energy else 0,
            'changed_vs_center':sum(a!=b for a,b in zip(colors,pixels[1])),
        }
    coverage=10000<=result['1']['visible_pixels']<=13000 and all(mask==masks[1] for mask in masks.values())
    centers=[result[str(i)]['brightness_center_x'] for i in (0,1,2)]
    movement=all(c is not None for c in centers) and centers[0]+4<centers[1]<centers[2]-4
    buffering=result['11']['changed_vs_center']==0
    normals=result['12']['changed_vs_center']==0
    mirror=result['13']['brightness_center_x'] is not None and abs(result['13']['brightness_center_x']-result['1']['brightness_center_x'])<1
    unlit_rgb=result['14'].get('mean_rgb',[0,0,0]);ambient_rgb=result['15'].get('mean_rgb',[0,0,0])
    unlit=unlit_rgb[2]>unlit_rgb[1]+40 and unlit_rgb[1]>unlit_rgb[0]+40
    ambient=min(ambient_rgb)>20 and max(ambient_rgb)<33 and max(ambient_rgb)-min(ambient_rgb)<1
    fill_rgb=result['16']['mean_rgb'];directional_rgb=result['17']['mean_rgb']
    fill=min(fill_rgb)>250 and max(fill_rgb)-min(fill_rgb)<1
    directional=min(directional_rgb)>145 and max(directional_rgb)<160 and max(directional_rgb)-min(directional_rgb)<1
    planar_back=shots[18].tobytes()==shots[15].tobytes()
    flicker_changes=sum(a!=b for a,b in zip(pixels[19],pixels[20]))
    flicker=flicker_changes>500 and shots[20].tobytes()==shots[21].tobytes()
    return dict(passed=coverage and movement and buffering and normals and mirror and unlit and ambient and fill and directional and planar_back and flicker,synthetic=True,
                flicker_replay=flicker,flicker_changed_pixels=flicker_changes,
                planar_fill=fill,infinite_directional=directional,planar_backface=planar_back,
                unlit_material_bypass=unlit,ambient_only=ambient,
                coverage=coverage,moving_light=movement,async_buffer_reuse=buffering,inverse_transpose=normals,mirrored_transform=mirror,frames=result)


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('captures',type=Path)
    report=check(parser.parse_args().captures);print(json.dumps(report,indent=2));return 0 if report['passed'] else 1

if __name__=='__main__':
    raise SystemExit(main())
