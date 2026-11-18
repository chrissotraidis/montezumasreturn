#!/usr/bin/env python3
"""Compare original cached local joints with the portable KIP sampler.

Response fixture only: native clip/frame observations are queries, never
controller inputs or injected gameplay positions. Transition blends are checked separately against observed local joint caches.
"""
import argparse
from collections import Counter,defaultdict
import csv
import json
from pathlib import Path
import struct
import subprocess


def check(native,assets,probe,stride,blended=False):
    data=(assets/'animations.bin').read_bytes()
    if data[:8]!=b'MR64AN01':raise ValueError('unsupported animation bundle')
    clips=defaultdict(list)
    count=struct.unpack_from('>H',data,8)[0]
    for c in range(count):
        o=16+20*c;name=data[o:o+8].rstrip(b'\0').decode()
        tracks=struct.unpack_from('>H',data,o+10)[0];offset=struct.unpack_from('>I',data,o+16)[0]
        nodes=[struct.unpack_from('>H',data,offset+16*k)[0] for k in range(tracks)]
        # The authored part order in these converted skeletons is ascending.
        if nodes!=sorted(nodes):raise ValueError('requires explicit authored part mapping')
        clips[name].append((c,nodes))
    queries=[];expected=[];names=Counter();excluded=Counter();seen=0
    with (native/'animation.csv').open() as source:
        for row in csv.DictReader(source):
            seen+=1
            if not blended and float(row['blend_elapsed'])<=.3:
                excluded['transition_window']+=1;continue
            candidates=clips.get(row['current'])
            if not candidates:
                excluded['unconverted_clip']+=1;continue
            if seen%stride:continue
            clip,nodes=candidates[0];node=int(row['node'])
            if node>=len(nodes):raise ValueError('native part out of range')
            if int(row['clip_frames'])!=struct.unpack_from('>H',data,16+20*clip+8)[0]-1:
                raise ValueError('native clip frame count differs')
            if blended:
                old=clips.get(row['previous']);previous=old[0][0] if old else -1
                queries.append(f"{previous} {row['previous_frame']} {clip} {row['current_frame']} {row['blend_elapsed']} {nodes[node]}\n")
            else:queries.append(f"{clip} {nodes[node]} {row['current_frame']}\n")
            # Original cache is row-vector; portable matrices are column-vector.
            expected.append([float(row[f'r{j}{i}']) for i in range(3) for j in range(3)]+[float(row[k]) for k in ('x','y','z')])
            names[row['current']]+=1
    if not queries:raise ValueError('no comparable native joints')
    process=subprocess.run([str(probe.resolve()),str((assets/'animations.bin').resolve())]+(['blend'] if blended else []),input=''.join(queries),text=True,capture_output=True,check=True)
    actual=[list(map(float,line.split())) for line in process.stdout.splitlines()]
    if len(actual)!=len(expected):raise ValueError('incomplete sampler response')
    errors=[max(abs(a-b) for a,b in zip(row,ref)) for row,ref in zip(actual,expected)]
    tolerance=.00002
    return dict(passed=max(errors)<=tolerance,native_read_only=True,response_fixture=True,
                gameplay_positions_injected=False,native_rows=seen,sampled_joints=len(queries),
                stride=stride,blended=blended,clips=dict(names),excluded=dict(excluded),max_component_error=max(errors),
                tolerance=tolerance,failed_samples=sum(e>tolerance for e in errors))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('native',type=Path);parser.add_argument('assets',type=Path)
    parser.add_argument('--probe',type=Path,default=Path('build/n64/animation_probe'))
    parser.add_argument('--stride',type=int,default=13)
    parser.add_argument('--blended',action='store_true')
    args=parser.parse_args()
    if args.stride<1:parser.error('stride must be positive')
    result=check(args.native,args.assets,args.probe,args.stride,args.blended)
    print(json.dumps(result,indent=2));return 0 if result['passed'] else 1


if __name__=='__main__':raise SystemExit(main())
