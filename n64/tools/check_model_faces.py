#!/usr/bin/env python3
"""Check actual mixed-model contacts, rotating poses and ROM snapshot continuity."""
import argparse
import csv
import json
import math
from pathlib import Path
import re
import struct


def poses(path):
    result={}
    for line in path.read_text().splitlines():
        w=line.split()
        if not w or w[0]!='MR64PATH':continue
        if len(w)!=20:raise ValueError('invalid path pose telemetry')
        values=tuple(map(float,w[5:]))
        if not values[0]:continue  # child frames without an independent path clock
        key=int(w[1]),int(w[2])
        if key in result:raise ValueError('duplicate path pose')
        result[key]=(int(w[3]),int(w[4]),*values)
    return result


def check(assets,host,rom,campaign):
    expected,actual=poses(host),poses(rom);bad=[]
    for key in expected.keys()|actual.keys():
        a,b=expected.get(key),actual.get(key)
        if a is None or b is None or a[:2]!=b[:2] or any(not math.isfinite(x) or not math.isfinite(y) or abs(x-y)>2e-6 for x,y in zip(a[2:],b[2:])):bad.append(key)
    data=(assets/'objects.bin').read_bytes();count=struct.unpack_from('>H',data,8)[0]
    model_faces={}
    for i in range(count):
        name,nodes,pad,first,tris,faces=struct.unpack_from('>8sHHIII',data,16+24*i)
        model_faces[name.rstrip(b'\0').decode('ascii')]=faces
    rows=list(csv.DictReader(campaign.open()));last=rows[-1]
    landed=[r for r in rows if r['room']=='BOOJUMP' and abs(float(r['player_z'])-45.35)<.2 and -3.1<float(r['player_y'])<-2.5]
    north=[r for r in rows if r['room']=='BOOJUMP' and float(r['player_z'])<39.5 and float(r['player_y'])>-4.7]
    restores=[tuple(map(int,m)) for m in re.findall(r'MR64 model snapshot tick=(\d+) bytes=(\d+)',rom.read_text())]
    host_restores=sum(line.startswith('MR64 snapshot restored') for line in host.read_text().splitlines())
    done='MR64 DONE ok model-face component ' in rom.read_text()
    passed=bool(actual) and not bad and model_faces.get('SPIFLIP')==26 and bool(landed) and bool(north) and last['room']=='HDKEE' and int(last['score'])==8500 and int(last['lives'])==3 and int(last['deaths'])==0 and len(restores)==1 and host_restores==6 and done
    return dict(passed=passed,host_pose_rows=len(expected),rom_pose_rows=len(actual),pose_tolerance=2e-6,
                spiflip_collision_faces=model_faces.get('SPIFLIP'),south_pad_rows=len(landed),north_ledge_rows=len(north),
                in_rom_restore=restores,host_restores=host_restores,first_pose_mismatches=sorted(bad)[:5])
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('assets','host','rom','campaign'):p.add_argument(name,type=Path)
    a=p.parse_args();report=check(a.assets,a.host,a.rom,a.campaign)
    print(json.dumps(report,indent=2));raise SystemExit(0 if report['passed'] else 1)
