#!/usr/bin/env bash
# Synthetic PCM equivalence; private disc effects through the actual RSP mixer.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
cd "$mr64_repo"
label="${1:-effect-streams-$(date +%Y%m%d-%H%M%S)}"
out="$mr64_repo/build/n64/campaign/$label"
[[ ! -e $out ]] || { echo "Choose a fresh run label: $out" >&2; exit 1; }
mkdir -p "$out"
git rev-parse HEAD > "$out/commit.txt"
git diff --stat > "$out/worktree.txt"
bash scripts/n64/doctor.sh > "$out/doctor.log"
bash scripts/n64/assets.sh t1 > "$out/assets.log"
# Build a private filesystem, so reference fixtures cannot enter a play ROM.
mkdir -p "$out/fs"
cp -R build/n64/fs/t1 "$out/fs/t1"
python3 n64/tools/effect_stream_fixture.py build/n64/assets/t1 "$out/fs/t1" "$out" \
    "$N64_INST/bin/audioconv64" build/n64/effects-cache > "$out/fixture.json"
make -C n64/engine -j8 BUILD_DIR="$out/obj" FS_ROOT="$out/fs" n5_effect_pairs.z64 > "$out/build.log" 2>&1
mv n64/engine/n5_effect_pairs.z64 "$out/equality.z64"
python3 scripts/n64/run_ares.py "$out/equality.z64" "$out/ares" --timeout 900 > "$out/ares.json"
python3 - "$out" <<'PY'
import json,re,sys
from pathlib import Path
out=Path(sys.argv[1]);fixture=json.loads((out/'fixture.json').read_text());log=(out/'ares/log.txt').read_text()
rows=re.findall(r'MR64 effect_pair id=(\d+) mode=(\d+) frames=(\d+) differences=(\d+) nonzero=(\d+)',log)
expected={(s['index'],m) for s in fixture['samples'] for m in range(4)}
assert len(rows)==fixture['cases'] and {(int(r[0]),int(r[1])) for r in rows}==expected
assert all(int(r[3])==0 and int(r[4])>0 for r in rows)
summary=re.search(r'MR64 effect_pairs count=(\d+) cases=(\d+) compared_frames=(\d+) nonzero=(\d+) rate=(\d+)',log)
assert summary and int(summary[1])==fixture['count'] and int(summary[2])==fixture['cases']
assert 'MR64 DONE ok effect stream equivalence' in log
result=dict(passed=True,count=int(summary[1]),cases=int(summary[2]),compared_frames=int(summary[3]),nonzero=int(summary[4]),rate=int(summary[5]),differences=0)
(out/'equality.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result))
PY
echo "ok      bitwise RSP effect streaming equivalence: $out"
