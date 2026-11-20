#!/usr/bin/env bash
# Local Temple performance gate through production input/animation/rendering.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
cd "$mr64_repo"
out="$mr64_repo/build/n64/campaign/${1:?fresh idle run label}"
[[ ! -e $out ]] || { echo "Choose a fresh label: $out" >&2; exit 1; }
mkdir -p "$out/fs/t1"
bash scripts/n64/assets.sh t1 > "$out/assets.log"
cp -R build/n64/fs/t1/. "$out/fs/t1/"
git rev-parse HEAD > "$out/base-commit.txt"
git diff > "$out/worktree.diff"
make -C n64/engine -j8 BUILD_DIR="$out/obj" FS_ROOT="$out/fs" n4_idle.z64 n4_early.z64 > "$out/build.log" 2>&1
mv n64/engine/n4_idle.z64 "$out/idle.z64"
mv n64/engine/n4_early.z64 "$out/early.z64"
runner_rc=0
python3 scripts/n64/run_ares.py "$out/early.z64" "$out/early-ares" --timeout 120 --audio "${MR64_AUDIO_DRIVER:-SDL}" --video-sync > "$out/early-ares.json" || runner_rc=$?
python3 - "$out" "$runner_rc" <<'PYEARLY'
from pathlib import Path
import json,re,sys
out=Path(sys.argv[1]);s=(out/'early-ares/log.txt').read_text()
m=re.search(r'MR64 early warm_ticks=626 measured_ticks=312 frames=(\d+) elapsed_us=(\d+) fps=([\d.]+) room=NGCAVE room_ok=1 drained=1',s)
assert m,s[-1000:]
frames,elapsed=int(m[1]),int(m[2])
passed=int(sys.argv[2])==0 and frames==156 and elapsed>0 and frames*1000000>=30*elapsed
(out/'early.json').write_text(json.dumps(dict(passed=passed,runner_exit=int(sys.argv[2]),frames=frames,elapsed_us=elapsed,fps=frames*1000000/elapsed,room='NGCAVE',real_joypad_poll=True,completed_queue=True),indent=2)+'\n')
if not passed:
    raise SystemExit(f'FAIL Temple early live: {frames*1000000/elapsed:.6f} fps; requires 30 fps and a successful runner')
PYEARLY
echo "ok      Temple early animated local 30 fps gate: $out"
runner_rc=0
python3 scripts/n64/run_ares.py "$out/idle.z64" "$out/ares" --timeout 240 --audio "${MR64_AUDIO_DRIVER:-SDL}" --video-sync > "$out/ares.json" || runner_rc=$?
python3 - "$out" "$runner_rc" <<'PY'
from pathlib import Path
import json,re,sys
out=Path(sys.argv[1]);s=(out/'ares/log.txt').read_text()
m=re.search(r'MR64 idle warm_ticks=1000 measured_ticks=1000 frames=(\d+) elapsed_us=(\d+) fps=([\d.]+) room=NGCAVE room_ok=1 drained=1',s)
assert m,s[-1000:]
frames,elapsed=int(m[1]),int(m[2])
passed=int(sys.argv[2])==0 and frames==500 and elapsed>0 and frames*1000000>=30*elapsed
(out/'idle.json').write_text(json.dumps(dict(passed=passed,runner_exit=int(sys.argv[2]),frames=frames,elapsed_us=elapsed,fps=frames*1000000/elapsed,room='NGCAVE',real_joypad_poll=True,completed_queue=True),indent=2)+'\n')
if not passed:
    raise SystemExit(f'FAIL Temple live idle: {frames*1000000/elapsed:.6f} fps; requires 30 fps and a successful runner')
PY
echo "ok      Temple live idle local 30 fps gate: $out"
