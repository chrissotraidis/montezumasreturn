#!/usr/bin/env bash
# Complete Temple, open Boss Start, save in PLACEX and reopen the note from the title.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
campaign="$(cd "${1:?directory built by campaign_assets.sh with boss-starts}" && pwd -P)"
route="$(cd "${2:?Temple ordinary finish directory}" && pwd -P)"
label="${3:?fresh label}"
[[ $label =~ ^[A-Za-z0-9][A-Za-z0-9._-]*$ && -f $campaign/staged/t1x/saveid.bin ]] || exit 2
mode="${4:-finish}"
case "$mode" in
    finish) target=n5_live_boss_start; options=() ;;
    early) target=n5_early_boss_start; options=(--early) ;;
    *) echo "Choose finish or early" >&2; exit 2 ;;
esac
cd "$mr64_repo"
export PATH="$PWD/local/n64/venv/bin:$PATH"
out="$PWD/build/n64/campaign/$label"
mkdir -p "$(dirname "$out")"
mkdir "$out"
cp -R "$campaign/staged" "$out/fs"
cp "$route/fs/t1/temple.bin" "$out/fs/t1/live-route.bin"
make -C "$out" -f "$PWD/n64/engine/Makefile" VPATH="$PWD/n64/engine" FS_ROOT="$out/fs" \
    BUILD_DIR="$out/obj" -j8 "$target.z64" n5_cold_boss_start.z64 > "$out/build.log" 2>&1
python3 scripts/n64/run_ares.py "$out/$target.z64" "$out/warm" --save-dir "$out/warm-save" \
    --save-memory --audio SDL --timeout 2100 > "$out/warm.json"
mkdir -p "$out/cold-save/Nintendo 64"
cp "$out/warm-save/Nintendo 64/$target.pak" "$out/cold-save/Nintendo 64/n5_cold_boss_start.pak"
python3 scripts/n64/run_ares.py "$out/n5_cold_boss_start.z64" "$out/cold" --save-dir "$out/cold-save" \
    --audio SDL --timeout 240 > "$out/cold.json"
python3 n64/tools/check_earned_boss_start.py ${options[@]+"${options[@]}"} "$route/host.csv" "$out/warm/log.txt" "$out/cold/log.txt" > "$out/result.json"
cat "$out/result.json"
