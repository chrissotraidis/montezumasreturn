#!/usr/bin/env bash
# Synthetic pad/menu and fresh private Controller Pak failure fixtures.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
cd "$mr64_repo"
label="${1:-controls-$(date +%Y%m%d-%H%M%S)}"
out="$mr64_repo/build/n64/campaign/$label"
[[ ! -e $out ]] || { echo "Choose a fresh run label: $out" >&2; exit 1; }
mkdir -p "$out"
git rev-parse HEAD > "$out/commit.txt"
git diff --stat > "$out/worktree.txt"
bash scripts/n64/doctor.sh > "$out/doctor.log"
bash scripts/n64/assets.sh t1 > "$out/assets.log"
bash scripts/n64/build.sh campaign pakfs pakmissing > "$out/build.log" 2>&1
for rom in n4_controls n4_pak_controls n4_pak_missing n4_pak_fs; do
    shasum -a 256 "build/n64/rom/$rom.z64" >> "$out/hashes.txt"
    python3 scripts/n64/run_ares.py "build/n64/rom/$rom.z64" "$out/$rom" --timeout 180 > "$out/$rom.json"
    if [[ $rom != n4_pak_fs ]]; then
        python3 n64/tools/check_audio_counters.py "$out/$rom/log.txt" > "$out/$rom-audio.json"
        python3 n64/tools/check_control_render.py "$out/$rom" > "$out/$rom-render.json"
    fi
done
echo "ok      scripted pad menus/restart and private Pak failure fixtures: $out"
