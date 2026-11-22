#!/usr/bin/env bash
# Actual RSP/RDP clipping and shared-model matrix regressions; synthetic assets.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
cd "$mr64_repo"
out="$mr64_repo/build/n64/diagnostics/${1:?fresh rendering run label}"
[[ ! -e $out ]] || { echo "Choose a fresh run label: $out" >&2; exit 1; }
mkdir -p "$out"
git rev-parse HEAD > "$out/commit.txt"
git diff > "$out/worktree.diff"
make -C n64/engine -j8 BUILD_DIR="$out/obj" n5_render.z64 n5_model_block.z64 n5_hud.z64 n5_room_seam.z64 > "$out/build.log" 2>&1
mv n64/engine/n5_render.z64 "$out/render.z64"
mv n64/engine/n5_model_block.z64 "$out/model-block.z64"
mv n64/engine/n5_hud.z64 "$out/hud.z64"
mv n64/engine/n5_room_seam.z64 "$out/room-seam.z64"
shasum -a 256 "$out/render.z64" "$out/model-block.z64" "$out/hud.z64" "$out/room-seam.z64" > "$out/rom-hash.txt"
python3 scripts/n64/run_ares.py "$out/render.z64" "$out/ares" --timeout 180 > "$out/ares.json"
python3 - "$out" <<'PY'
from pathlib import Path
import json,re,sys
out=Path(sys.argv[1]);log=(out/'ares/log.txt').read_text()
rows=[tuple(map(int,m)) for m in re.findall(r'MR64 render case=(\d+) clear_pixels=(\d+) sampled_pixels=(\d+)',log)]
assert rows==[(i,0,59904) for i in range(8)],rows
assert len(list((out/'ares').glob('frame-*.png')))==10
faces=[tuple(map(int,m)) for m in re.findall(r'MR64 backface mirror=(\d+) front_pixels=(\d+) sampled_pixels=(\d+)',log)]
assert faces==[(mirror,4096,4096) for mirror in range(2)],faces
(out/'coverage.json').write_text(json.dumps(dict(passed=True,cases=8,sampled_pixels_per_case=59904,clear_pixels=0),indent=2)+'\n')
(out/'backface.json').write_text(json.dumps(dict(passed=True,cases=2,front_pixels_per_case=4096,mirrored_and_plain=True),indent=2)+'\n')
PY
echo "ok      synthetic enclosed-room clipping: $out"
python3 scripts/n64/run_ares.py "$out/model-block.z64" "$out/model-ares" --timeout 90 > "$out/model-ares.json"
python3 - "$out" <<'PYMODEL'
from pathlib import Path
import json,re,sys
out=Path(sys.argv[1]);log=(out/'model-ares/log.txt').read_text()
rows=[tuple(map(int,m)) for m in re.findall(r'MR64 model_block cached=(\d+) sample=(\d+) filled=(\d+) differences=(\d+) ok=(\d+)',log)]
assert len(rows)==18,rows
assert [(r[0],r[1]) for r in rows]==[(cached,sample) for cached in range(3) for sample in range(6)],rows
assert all(filled>500 and differences==0 and ok for _,_,filled,differences,ok in rows),rows
assert len(list((out/'model-ares').glob('frame-*.png')))==4
(out/'model-coverage.json').write_text(json.dumps(dict(passed=True,poses=6,instances=2,nodes_per_model=3,cache_modes=3,compared_pixels=12*320*240),indent=2)+'\n')
PYMODEL
echo "ok      shared-model per-instance node matrices: $out"
python3 scripts/n64/run_ares.py "$out/hud.z64" "$out/hud-ares" --timeout 120 > "$out/hud-ares.json"
python3 - "$out" <<'PYHUD'
from pathlib import Path
import json,re,sys
out=Path(sys.argv[1]);log=(out/'hud-ares/log.txt').read_text()
rows=[tuple(map(int,m)) for m in re.findall(r'MR64 hud_block sample=(\d+) cached=(\d+) different_pixels=(\d+)',log)]
assert rows==[(sample,cached,0) for sample in range(36) for cached in range(2)],rows
assert len(list((out/'hud-ares').glob('frame-*.png')))==3
(out/'hud-coverage.json').write_text(json.dumps(dict(passed=True,cases=36,compared_pixels=36*320*240),indent=2)+'\n')
PYHUD
echo "ok      cached HUD pixels and caller render mode: $out"

python3 scripts/n64/run_ares.py "$out/room-seam.z64" "$out/seam-ares" --timeout 180 > "$out/seam-ares.json"
python3 - "$out" <<'PYSEAM'
from pathlib import Path
import json,re,sys
out=Path(sys.argv[1]);log=(out/'seam-ares/log.txt').read_text()
rows=[tuple(map(int,m)) for m in re.findall(r'MR64 room_seam sample=(\d+) slot=(\d+) mirror=(\d+) cached=(\d+) clear_pixels=(\d+)',log)]
assert rows==[(i,i%2,int(i>=12),int(i%3!=0),0) for i in range(24)],rows
assert len(list((out/'seam-ares').glob('frame-*.png')))==24
(out/'seam-coverage.json').write_text(json.dumps(dict(passed=True,cases=24,mirrors=2,matrix_slots=2,cached_and_transient=True,clear_pixels=0),indent=2)+'\n')
PYSEAM
echo "ok      adjacent room matrix precision and command binding: $out"
