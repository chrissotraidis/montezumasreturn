#!/usr/bin/env python3
"""Native constructor/substep response fixture; separate from key-only gameplay.

Uses the native audit's initial state and dt, never positions during motion.
Reports later contact divergence separately from the initial response gates.
"""
import argparse
import csv
import json
from pathlib import Path
import subprocess


def read(path):
    with path.open() as source:return list(csv.DictReader(source))


def run(sim,assets,output,slot,ctor,steps):
    fixture=output.with_suffix('.txt')
    fixture.write_text(str(slot)+' '+' '.join(ctor[k] for k in ('x','y','z','vx','vy','vz'))+'\n'+'\n'.join(map(str,steps))+'\n')
    with output.open('w') as target:
        subprocess.run([str(sim),str(assets/'level.bin'),str(assets/'t1rec.bin'),'passive',str(fixture)],stdout=target,check=True)
    return read(output)


def check(native,sim,assets,out):
    out.mkdir(parents=True,exist_ok=True)
    result={"native_response_fixture":True,"gameplay_evidence":False}
    constructors=read(native/'physics-init.csv')
    feather=next((x for x in constructors if float(x['mass'])==20),None)
    if feather:
        entity_rows=read(native/'entities.csv')
        address=f'{int(feather["physics"],16)-0x25e:08x}'
        if not any(x['object']==address and 0<int(x['tick'])-int(feather['tick'])<=2 and x.get('orientation_yaw') for x in entity_rows):feather=None
    if feather:
        # Native allocation addresses can be reused. Select the first matching
        # lifetime after this constructor, stopping at its first absence.
        address=f'{int(feather["physics"],16)-0x25e:08x}'
        rows=[x for x in read(native/'entities.csv') if x['object']==address and int(x['tick'])>int(feather['tick'])]
        contiguous=[]
        for row in rows:
            if contiguous and int(row['tick'])!=int(contiguous[-1]['tick'])+1:break
            contiguous.append(row)
        rows=contiguous
        campaign={int(x['tick']):x for x in read(native/'campaign.csv')}
        steps=[float(campaign[int(row['tick'])-1]['sim_dt'])/10 for row in rows for _ in range(10)]
        actual=run(sim,assets,out/'feather.csv',-1,feather,steps)
        def errors(count):
            return {"position":max(abs(float(actual[10*i+9][a])-float(rows[i][a])) for i in range(count) for a in ('x','y','z')),
                    "velocity":max(abs(float(actual[10*i+9][a])-float(rows[i][a])) for i in range(count) for a in ('vx','vy','vz')),
                    "yaw":max(abs(float(actual[10*i+9]['yaw'])+float(rows[i]['orientation_yaw'])) for i in range(count)),
                    "pitch":max(abs(float(actual[10*i+9]['pitch'])-float(rows[i]['orientation_pitch'])) for i in range(count))}
        initial=errors(10);later=errors(len(rows))
        result['feather']={"first_frames":10,"initial_errors":initial,"all_observed_frames":len(rows),"later_errors":later,
                           "yaw_convention":"portable visual yaw = -native orientation yaw",
                           "passed":all(x<1e-5 for x in initial.values())}
    gem=next((x for x in constructors if float(x['mass'])==75),None)
    if gem:
        source=read(native/'physics-steps.csv')
        source=[x for x in source if x['physics']==gem['physics'] and int(x['tick'])>int(gem['tick'])]
        raw=(assets/'actors.bin').read_bytes();count=int.from_bytes(raw[8:10],'big')
        slot=next(i for i in range(count) if raw[16+124*i+20]==3)
        actual=run(sim,assets,out/'gem.csv',slot,gem,[x['h'] for x in source])
        def errors(count):
            return {"y":max(abs(float(actual[i]['y'])-float(source[i+1]['old_y'])) for i in range(count)),
                    "vy":max(abs(float(actual[i]['vy'])-float(source[i].get('reached_vy',source[i].get('reached_y')))) for i in range(count))}
        initial=errors(100)
        result['gem']={"first_substeps":100,"initial_errors":initial,"all_substeps":len(source),"later_errors":errors(len(source)-1),
                       "passed":initial['y']<.001 and initial['vy']<.02}
    result['passed']=bool(feather or gem) and all(result[k]['passed'] for k in ('feather','gem') if k in result)
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('native',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--assets',type=Path,default=Path('build/n64/fs/t1'));p.add_argument('--sim',type=Path,default=Path('build/n64/sim'))
    a=p.parse_args();report=check(a.native,a.sim.resolve(),a.assets,a.output);print(json.dumps(report,indent=2));raise SystemExit(0 if report['passed'] else 1)
