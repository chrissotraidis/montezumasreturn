#!/usr/bin/env bash
# Private earned T2 two-generation Pak, reboot and corrupt-newest fallback.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
cd "$mr64_repo"
base="$mr64_repo/build/n64/level-runs/${1:?component label}"
out="$mr64_repo/build/n64/level-runs/${2:?fresh label}"
[[ -f $base/host.csv && -d $base/fs/t1 && ! -e $out ]] || exit 1
mkdir -p "$out/fs/t1"
cp -R "$base/fs/t1/." "$out/fs/t1/"
git rev-parse HEAD > "$out/commit.txt"
git diff --stat > "$out/worktree.txt"
python3 - "$base" "$out" <<'PY'
import csv,json,sys
from pathlib import Path
base,out=map(Path,sys.argv[1:])
with (base/'host.csv').open() as f:
    r=csv.DictReader(f); fields=r.fieldnames; rows=list(r)
attached=[r for r in rows if r['room']=='ENDOR' and r['locomotion']=='4' and r['checkpoint']=='1' and int(r['lives'])>0]
assert len(attached)>=30 and all(int(r['tick'])==int(attached[0]['tick'])+i for i,r in enumerate(attached[:30]))
checkpoint=attached[29]
checkpoint_tick=int(checkpoint['tick'])
(out/'checkpoint.json').write_text(json.dumps(checkpoint,indent=2)+'\n')
with (out/'expected-reboot.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(r for r in rows if int(r['tick'])>=checkpoint_tick)
PY
for phase in write read fallback; do
  python3 - "$out" "$phase" <<'PY'
import json,struct,sys
from pathlib import Path
out=Path(sys.argv[1]);phase=sys.argv[2];r=json.loads((out/'checkpoint.json').read_text())
(out/'fs/t1/pak-probe.bin').write_bytes(struct.pack('>5I',1 if phase=='write' else 2,int(r['tick'])-1,int(r['score']),int(r['treasure']),1 if phase=='fallback' else 2))
PY
  mkdir -p "$out/$phase-rom"
  make -C n64/engine -j8 BUILD_DIR="$out/$phase-obj" FS_ROOT="$out/fs" n5_t2_pak.z64 > "$out/$phase-build.log" 2>&1
  mv n64/engine/n5_t2_pak.z64 "$out/$phase-rom/t2-pak.z64"
  shasum -a 256 "$out/$phase-rom/t2-pak.z64" > "$out/$phase-rom-hash.txt"
  if [[ $phase == write ]]; then
    python3 scripts/n64/run_ares.py "$out/$phase-rom/t2-pak.z64" "$out/$phase" --timeout 1200 --save-memory --save-dir "$out/pak" > "$out/$phase.json"
  else
    pakdir="$out/pak"
    [[ $phase != fallback ]] || pakdir="$out/fallback-pak"
    python3 scripts/n64/run_ares.py "$out/$phase-rom/t2-pak.z64" "$out/$phase" --timeout 400 --save-dir "$pakdir" > "$out/$phase.json"
  fi
  python3 n64/tools/campaign_log.py "$out/$phase/log.txt" "$out/$phase.csv" "$out/$phase-entities.csv" > "$out/$phase-extract.log"
  reference="$out/expected-reboot.csv"
  [[ $phase != write ]] || reference="$base/host.csv"
  python3 n64/tools/compare_replay.py "$reference" "$out/$phase.csv" > "$out/$phase-parity.json"
  python3 n64/tools/check_audio_counters.py "$out/$phase/log.txt" > "$out/$phase-audio.json"
  python3 - "$out" "$phase" <<'PY'
import hashlib,json,re,struct,sys
from pathlib import Path
out=Path(sys.argv[1]);phase=sys.argv[2];log=(out/phase/'log.txt').read_text()
assert log.count('MR64 pak sentinel preserved=512')==2
if phase=='write':
    saved=re.search(r'pak roundtrip generation=2 bytes=(\d+)',log)
    assert saved and 40<int(saved[1])<=14336
    expected_size=int(saved[1])
    expected_asset=struct.unpack('>I',(out/'fs/t1/saveid.bin').read_bytes())[0]
    files=list((out/'pak').rglob('*.pak'));assert len(files)==1,files
    image=files[0];data=image.read_bytes();(out/'checkpoint-written.pak').write_bytes(data)
    headers=[]
    for pos in range(0,len(data),256):
        if data[pos:pos+8]!=b'MR64SV05':continue
        size,crc,asset,generation=struct.unpack_from('>4I',data,pos+8)
        assert size==expected_size and asset==expected_asset
        assert struct.unpack_from('>H',data,pos+38)[0]==15
        headers.append((generation,pos))
    assert sorted(g for g,p in headers)==[1,2],headers
    corrupt=bytearray(data);pos=next(p for g,p in headers if g==2);corrupt[pos+40]^=128
    target=out/'fallback-pak'/image.relative_to(out/'pak');target.parent.mkdir(parents=True);target.write_bytes(corrupt)
    (out/'fallback-written.pak').write_bytes(corrupt)
    (out/'physical-notes.json').write_text(json.dumps({'headers':headers,'size':expected_size,'sha256':hashlib.sha256(data).hexdigest()},indent=2)+'\n')
else:
    generation=1 if phase=='fallback' else 2
    cursor=int(json.loads((out/'checkpoint.json').read_text())['tick'])-1
    assert f'pak reboot generation={generation} input_tick={cursor}' in log
    assert f'pak checkpoint rope=0 copies={generation}' in log
    assert 'pak saved' not in log
    directory=out/('fallback-pak' if phase=='fallback' else 'pak')
    files=list(directory.rglob('*.pak'));assert len(files)==1
    original=out/('fallback-written.pak' if phase=='fallback' else 'checkpoint-written.pak')
    assert files[0].read_bytes()==original.read_bytes()
PY
done
echo "ok      T2 two-generation Pak, reboot and corrupt-newest fallback: $out"
