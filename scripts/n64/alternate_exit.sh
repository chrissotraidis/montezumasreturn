#!/usr/bin/env bash
# Build an isolated cartridge from the alternate's authored entrance and verify its exit.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
cd "$mr64_repo"
stage="${1:?archive stem}"
label="${2:?fresh run label}"
case "$stage" in t1|rec|un|platter|christ|wood) ;; *) exit 2 ;; esac
[[ "$label" =~ ^[A-Za-z0-9._-]+$ ]] || exit 2
out="$mr64_repo/build/n64/alternate-exits/$label"
mkdir -p "$(dirname "$out")"
mkdir "$out"
export PATH="$mr64_repo/local/n64/venv/bin:$PATH"
record="$(echo "$stage" | tr '[:lower:]' '[:upper:]')X.LEV"
MR64_FS_ROOT="$out/staged" MR64_ASSET_OUT="$out/assets" MR64_SCENE_LIGHTING=1 MR64_ROOM_LIGHTING=flat \
MR64_FRONTEND_ASSETS=0 MR64_INCLUDE_TEST_RECORDINGS=0 bash scripts/n64/assets.sh "$stage" "$record" >"$out/assets.log" 2>&1
mkdir "$out/fs"
mv "$out/staged/$stage" "$out/fs/t1"
python3 - "$out/neutral.bin" <<'PY'
from pathlib import Path
import struct, sys
Path(sys.argv[1]).write_bytes(b"MR64RP01" + struct.pack(">IfH", 1, .016, 0))
PY
export MR64_SIM_BINARY="$out/sim" MR64_SIM_LEVEL="$out/assets/level.bin" MR64_SIM_RECORDING="$out/neutral.bin"
MR64_START_FIRST=1 bash scripts/n64/sim.sh "$out/sim-build.log"
MR64_START_FIRST=1 MR64_LEVEL_NAME="${stage}x" python3 n64/tools/sim_feedback.py fixtures.alternate_boss_exit \
    "$out/fs/t1/temple.bin" --assets "$out/assets" --recording "$out/neutral.bin" --dt .016 \
    --trace "$out/host.csv" >"$out/host.log" 2>&1
make -C "$out" -f "$mr64_repo/n64/engine/Makefile" VPATH="$mr64_repo/n64/engine" BUILD_DIR="$out/obj" \
    FS_ROOT="$out/fs" -j8 n5_alternate_exit.z64 >"$out/build.log" 2>&1
python3 scripts/n64/run_ares.py "$out/n5_alternate_exit.z64" "$out/ares" --timeout 1200 --audio SDL >"$out/ares.json"
log="$out/ares/log.txt"
grep -q '^MR64 DONE ok alternate level exit frames=' "$log"
python3 n64/tools/campaign_log.py "$log" "$out/rom.csv" "$out/entities.csv" >"$out/extract.log"
python3 n64/tools/compare_replay.py "$out/host.csv" "$out/rom.csv" >"$out/parity.json"
python3 n64/tools/check_audio_counters.py "$log" >"$out/audio.json"
python3 n64/tools/av_log.py "$log" "$out/captures" --alternate-exit >"$out/av.json"
