#!/usr/bin/env bash
# Start with the private earned Cat Pak fixture, then drive both maps and all of Lair.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
campaign="$(cd "${1:?assembled campaign directory}" && pwd -P)"
cat_fixture="$(cd "${2:?earned Cat fixture directory with cat-earned.pak and cat-tail.bin}" && pwd -P)"
label="${3:?fresh run label}"
[[ "$label" =~ ^[A-Za-z0-9][A-Za-z0-9._-]*$ ]] || exit 2
cd "$mr64_repo"
export PATH="$PWD/local/n64/venv/bin:$PATH"
out="$PWD/build/n64/campaign/$label"
mode="${4:-all}"
if [[ $mode == all || $mode == prepare ]]; then
    mkdir -p "$(dirname "$out")"
    mkdir "$out" "$out/fs"
    cp -R "$campaign/staged/." "$out/fs/"
    cp "$cat_fixture/cat-tail.bin" "$out/fs/rec/"
    cp "$cat_fixture/cat-earned.pak" "$out/cat-earned.pak"
    export MR64_START_FIRST=1 MR64_LEVEL_NAME=un MR64_SIM_BINARY="$out/sim"
    export MR64_SIM_LEVEL="$out/fs/un/level.bin" MR64_SIM_RECORDING="$out/fs/rec/cat-tail.bin"
    bash scripts/n64/sim.sh "$out/sim.log" feedback </dev/null > "$out/sim-build.log"
    fixture=fixtures.lair_n64_live
    if [[ $(head -c 8 "$out/fs/un/gameplay.bin") == MR64GP02 ]]; then
        fixture=fixtures.lair_n64_landings
    fi
    python3 n64/tools/sim_feedback.py "$fixture" "$out/fs/un/lair.bin" \
        --assets "$out/fs/un" --recording "$MR64_SIM_RECORDING" --dt .016 --max-ticks 85000 \
        --trace "$out/host.csv" > "$out/host.log" 2>&1
    make -C "$out" -f "$PWD/n64/engine/Makefile" VPATH="$PWD/n64/engine" FS_ROOT="$out/fs" \
        BUILD_DIR="$out/obj" -j8 n5_live_lair.z64 > "$out/build.log" 2>&1
elif [[ $mode != run ]]; then
    echo "Expected all, prepare or run" >&2; exit 2
fi
if [[ $mode != prepare ]]; then
    run="$(mktemp -d "$out/run.XXXXXX")"
    mkdir -p "$run/saves/Nintendo 64"
    pak="$run/saves/Nintendo 64/n5_live_lair.pak"
    cp "$out/cat-earned.pak" "$pak"
    echo "$run"
    python3 scripts/n64/run_ares.py "$out/n5_live_lair.z64" "$run/ares" --timeout 2400 \
        --save-memory --save-dir "$run/saves" --audio SDL > "$run/result.json"
    cmp "$pak" "$out/cat-earned.pak"
    python3 n64/tools/check_live_lair.py "$out/host.csv" "$run/ares/log.txt" --art "$campaign" > "$run/parity.json"
    python3 n64/tools/check_audio_counters.py "$run/ares/log.txt" > "$run/audio.json"
    cat "$run/parity.json"
fi
