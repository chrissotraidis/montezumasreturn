#!/usr/bin/env bash
# Load an earned Circus Pak, finish Circus, then play all of Spikes and Rat.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
campaign="$(cd "${1:?campaign asset directory}" && pwd -P)"
circus="$(cd "${2:?earned Circus-to-Spikes transfer directory}" && pwd -P)"
spikes="$(cd "${3:?fixed-clock Spikes directory with input.bin and host.csv}" && pwd -P)"
rat="$(cd "${4:?fixed-clock Rat directory with input.bin and host.csv}" && pwd -P)"
label="${5:?fresh build label}"
[[ $label =~ ^[A-Za-z0-9][A-Za-z0-9._-]*$ ]] || exit 2
cd "$mr64_repo"
export PATH="$PWD/local/n64/venv/bin:$PATH"
out="$PWD/build/n64/campaign/$label"
case "${6:-all}" in
    prepare|all)
        mkdir -p "$(dirname "$out")"
        mkdir "$out"
        cp -R "$campaign/staged" "$out/fs"
        cp "$circus/fs/flingy/flingy-tail.bin" "$out/fs/flingy/live-route.bin"
        cp "$spikes/input.bin" "$out/fs/t2/live-route.bin"
        cp "$rat/input.bin" "$out/fs/christ/live-route.bin"
        make -C "$out" -f "$PWD/n64/engine/Makefile" VPATH="$PWD/n64/engine" \
            FS_ROOT="$out/fs" BUILD_DIR="$out/obj" -j8 n5_late_chain.z64 >"$out/build.log" 2>&1
        [[ ${6:-all} != prepare ]] || exit 0 ;;
    run) ;;
    *) exit 2 ;;
esac
run="$(mktemp -d "$out/run.XXXXXX")"
mkdir -p "$run/saves/Nintendo 64"
pak="$run/saves/Nintendo 64/n5_late_chain.pak"
cp "$circus/seed.pak" "$pak"
python3 scripts/n64/run_ares.py "$out/n5_late_chain.z64" "$run/ares" --timeout 3200 \
    --save-memory --save-dir "$run/saves" --audio SDL >"$run/result.json"
python3 n64/tools/check_live_chain.py --circus-start 36670 "$run/ares/log.txt" \
    "$circus/host.csv" "$spikes/host.csv" "$rat/host.csv" >"$run/chain.json"
python3 n64/tools/check_audio_counters.py "$run/ares/log.txt" >"$run/audio.json"
cat "$run/chain.json"
