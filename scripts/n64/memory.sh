#!/usr/bin/env bash
# Asset-free real-allocator check: retain a peak freed before the frame sample.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
cd "$mr64_repo"
out="$mr64_repo/build/n64/diagnostics/${1:?fresh memory run label}"
[[ ! -e $out ]] || { echo "Choose a fresh run label: $out" >&2; exit 1; }
mkdir -p "$out"
git rev-parse HEAD > "$out/commit.txt"
git diff > "$out/worktree.diff"
make -C n64/engine -j8 BUILD_DIR="$out/obj" n5_memory_pulse.z64 > "$out/build.log" 2>&1
mv n64/engine/n5_memory_pulse.z64 "$out/memory.z64"
shasum -a 256 "$out/memory.z64" > "$out/rom-hash.txt"
python3 scripts/n64/run_ares.py "$out/memory.z64" "$out/ares" --timeout 90 > "$out/ares.json"
python3 - "$out" <<'PYMEMORY'
from pathlib import Path
import json,re,sys
out=Path(sys.argv[1]);log=(out/'ares/log.txt').read_text()
required=int(re.search(r'MR64 memory_pulse bytes=3145728 required_footprint=(\d+) freed_before_frame=1',log)[1])
memory={key:int(value) for key,value in re.findall(r'(\w+)=(\d+)',re.search(r'MR64 memory .+',log)[0])}
assert 'MR64 heap_observer footprint=allocation used=frame' in log
assert required<=memory['footprint_peak']<=memory['ram']==8388608,(required,memory)
(out/'memory.json').write_text(json.dumps(dict(passed=True,required_footprint=required,memory=memory,scope='temporary allocation freed before first frame sample'),indent=2)+'\n')
PYMEMORY
echo "ok      transient allocation footprint: $out"
