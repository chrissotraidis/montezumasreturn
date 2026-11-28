#!/usr/bin/env bash
# Build a private six-room Dragonfly opening and replay the drain swim.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
cd "$mr64_repo"
out=${1:?supply a fresh private build directory}
reference=${2:?supply the private native Dragonfly drain campaign.csv}
[[ $out = /* ]] || out="$mr64_repo/$out"
mkdir "$out"
export MR64_INCLUDE_TEST_RECORDINGS=0 MR64_SCENE_LIGHTING=1 MR64_ROOM_LIGHTING=flat
export MR64_DRAGONFLY_DRAIN_PROBE=1 MR64_FS_ROOT="$out/fs" MR64_ASSET_OUT="$out/assets"
bash scripts/n64/assets.sh water WATER.LEV >"$out/convert.log"
mv "$out/fs/water" "$out/fs/t1"
make -C n64/engine -j8 BUILD_DIR="$out/live-obj" FS_ROOT="$out/fs" n5_level_play.z64 >"$out/live-build.log"
mv n64/engine/n5_level_play.z64 "$out/drain-probe.z64"
python3 scripts/n64/rom_order.py "$out/drain-probe.z64" "$out/drain-probe.n64"
python3 - "$out/neutral.bin" <<'PY'
from pathlib import Path
import struct, sys
Path(sys.argv[1]).write_bytes(b"MR64RP01"+struct.pack(">IfH",1,.016,0))
PY
export MR64_START_FIRST=1 MR64_LEVEL_NAME=water
export MR64_SIM_BINARY="$out/sim" MR64_SIM_LEVEL="$out/assets/level.bin" MR64_SIM_RECORDING="$out/neutral.bin"
bash scripts/n64/sim.sh "$out/sim.log" >"$out/sim-build.log"
python3 n64/tools/sim_feedback.py fixtures.dragonfly_n64_drain "$out/input.bin" \
    --assets "$out/assets" --recording "$out/neutral.bin" --trace "$out/host.csv" --dt-from "$reference" >"$out/host.log" 2>&1
cp "$out/input.bin" "$out/fs/t1/temple.bin"
make -C n64/engine -j8 BUILD_DIR="$out/replay-obj" FS_ROOT="$out/fs" n5_level_prefix_av.z64 >"$out/replay-build.log"
mv n64/engine/n5_level_prefix_av.z64 "$out/route.z64"
python3 scripts/n64/run_ares.py "$out/route.z64" "$out/ares" --timeout 240 --audio SDL >"$out/ares.json"
python3 n64/tools/campaign_log.py "$out/ares/log.txt" "$out/rom.csv" "$out/rom-entities.csv"
python3 n64/tools/compare_replay.py "$out/host.csv" "$out/rom.csv" >"$out/parity.json"
python3 n64/tools/check_audio_counters.py "$out/ares/log.txt" >"$out/audio.json"
python3 n64/tools/check_residency.py "$out/assets" "$out/ares/log.txt" >"$out/residency.json"
python3 n64/tools/av_log.py "$out/ares/log.txt" "$out/captures" >"$out/av.json"
python3 n64/tools/check_profile.py "$out/ares/log.txt" --dragonfly-drain-prefix --completion 'ok direct level input prefix' >"$out/profile.json"
python3 n64/tools/check_dragonfly_drain.py "$reference" "$out/host.csv" "$out/rom.csv" >"$out/outcome.json"
