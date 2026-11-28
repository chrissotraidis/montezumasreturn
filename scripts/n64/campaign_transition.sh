#!/usr/bin/env bash
# Reuse the already earned fixed-clock route and its independent host trace.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
campaign="$(cd "${1:?supply a directory built by campaign_assets.sh}" && pwd -P)"
route="$(cd "${2:?supply a completed temple_live_finish.sh directory}" && pwd -P)"
label="${3:-temple-to-cat-$(date -u +%Y%m%d-%H%M%S)}"
[[ "$label" =~ ^[A-Za-z0-9][A-Za-z0-9._-]*$ ]] || { echo "Use a fresh build label" >&2; exit 2; }
cd "$mr64_repo"
out="$mr64_repo/build/n64/campaign/$label"
mkdir -p "$(dirname "$out")"
mkdir "$out"
cp -R "$campaign/staged" "$out/fs"
cp "$route/fs/t1/temple.bin" "$out/fs/t1/temple.bin"
export PATH="$mr64_repo/local/n64/venv/bin:$PATH"
make -C "$out" -f "$mr64_repo/n64/engine/Makefile" VPATH="$mr64_repo/n64/engine" \
    FS_ROOT="$out/fs" BUILD_DIR="$out/obj" -j8 n5_campaign_transition.z64 >"$out/build.log" 2>&1
python3 scripts/n64/run_ares.py "$out/n5_campaign_transition.z64" "$out/ares" --audio SDL \
    --timeout "${MR64_LIVE_FINISH_TIMEOUT:-3600}" >"$out/result.json"
python3 n64/tools/check_live_finish.py "$route/host.csv" "$out/ares/log.txt" --campaign-transition >"$out/transition.json"
python3 n64/tools/check_audio_counters.py "$out/ares/log.txt" >"$out/audio.json"
python3 n64/tools/check_cat_entry.py "$route/sim" "$out/fs/rec/level.bin" "$route/retail.bin" \
    "$out/ares/log.txt" >"$out/cat-controls.json"
cat "$out/transition.json"
