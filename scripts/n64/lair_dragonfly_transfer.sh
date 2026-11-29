#!/usr/bin/env bash
# Earn a Lair note from its full normal-entry recording, then play the tail on cartridge.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
campaign="$(cd "${1:?directory built by campaign_assets.sh}" && pwd -P)"
route="$(cd "$(dirname -- "${2:?complete normal Lair recording}")" && pwd -P)/$(basename -- "$2")"
label="${3:?fresh run label}"
[[ "$label" =~ ^[A-Za-z0-9][A-Za-z0-9._-]*$ ]] || exit 2
cd "$mr64_repo"
export PATH="$PWD/local/n64/venv/bin:$PATH"
out="$PWD/build/n64/campaign/$label"
run_transfer() {
    local run
    run="$(mktemp -d "$out/run.XXXXXX")"
    echo "$run"
    mkdir -p "$run/saves/Nintendo 64"
    pak="$run/saves/Nintendo 64/n5_lair_dragonfly_transfer.pak"
    cp "$out/seed.pak" "$pak"
    python3 scripts/n64/run_ares.py "$out/n5_lair_dragonfly_transfer.z64" "$run/ares" --timeout 300 \
        --save-memory --save-dir "$run/saves" --audio SDL > "$run/result.json"
    mkdir "$run/extracted"
    (cd "$run/extracted" && cpaktool extract "$pak")
    cmp "$out/notes/MR64.HB-LAVALORD.A" "$run/extracted/MR64.HB-LAVALORD.A"
    test -s "$run/extracted/MR64.HB-DRAGONFLY.A"
    python3 n64/tools/check_lair_dragonfly_transfer.py "$out/host.csv" "$run/ares/log.txt" "$campaign" > "$run/transfer.json"
    cat "$run/transfer.json"
    python3 n64/tools/check_audio_counters.py "$run/ares/log.txt" > "$run/audio.json"
}

mode="${4:-all}"
case "$mode" in
    run) run_transfer; exit ;;
    all|prepare) ;;
    *) echo "Expected all, prepare or run" >&2; exit 2 ;;
esac
mkdir -p "$(dirname "$out")"
mkdir "$out"
mkdir "$out/notes"
mkdir "$out/fs"
cp -R "$campaign/staged/." "$out/fs/"
export MR64_START_FIRST=1 MR64_LEVEL_NAME=un MR64_SIM_BINARY="$out/sim"
export MR64_SIM_LEVEL="$out/fs/un/level.bin" MR64_SIM_RECORDING="$route"
if [[ -z ${SDKROOT:-} ]] && command -v xcrun >/dev/null; then export SDKROOT="$(xcrun --sdk macosx --show-sdk-path)"; fi
bash scripts/n64/sim.sh "$out/sim.log" feedback </dev/null > "$out/sim-build.log"
MR64_SNAPSHOT_TICKS=37001 MR64_SNAPSHOT_EXPORT="$out/notes/MR64.HB-LAVALORD.A" \
    python3 n64/tools/sim_feedback.py fixtures.temple_n64 "$out/replayed.bin" --assets "$out/fs/un" \
    --recording "$route" --inputs-from "$route" --trace "$out/host.csv" > "$out/host.log" 2>&1
cmp "$route" "$out/replayed.bin"
python3 - "$route" "$out/fs/un/lair-tail.bin" <<'PY'
from pathlib import Path
import struct, sys
raw = Path(sys.argv[1]).read_bytes()
if len(raw) != 12+38092*6:
    raise ValueError("Expected the complete normal-entry Lair boss route")
Path(sys.argv[2]).write_bytes(raw[:8]+struct.pack(">I",1092)+raw[12+37000*6:])
PY
make -C "$out" -f "$PWD/n64/engine/Makefile" VPATH="$PWD/n64/engine" \
    BUILD_DIR="$out/obj" FS_ROOT="$out/fs" -j8 n5_lair_dragonfly_transfer.z64 > "$out/build.log" 2>&1
cpaktool format --size 32 "$out/seed.pak"
cpaktool add "$out/seed.pak" "$out/notes/MR64.HB-LAVALORD.A"
if [[ $mode == all ]]; then run_transfer; fi
