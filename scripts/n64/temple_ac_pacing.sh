#!/usr/bin/env bash
# Prepare from a completed live Temple host route, or measure a prepared build.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
cd "$mr64_repo"
export PATH="$mr64_repo/local/n64/venv/bin:$PATH"
mode=${1:?expected prepare or run}
out=${2:?private output directory}
case "$mode" in
    prepare)
        fs=${3:?standalone filesystem containing t1}
        sim=${4:?current host simulator}
        route=${5:?ordinary Temple controller recording}
        trace=${6:?matching host trace}
        tick=${7:?first saved room tick}
        profile=${8:-android}
        case "$profile" in
            android) export MR64_PLAYER_OPENING=1 MR64_RDP_COMPAT=1 ;;
            replay) export MR64_PLAYER_OPENING=0 MR64_RDP_COMPAT=0 ;;
            *) echo "Expected android or replay for the renderer profile" >&2; exit 2 ;;
        esac
        mkdir "$out"
        cp -R "$fs" "$out/fs"
        out=$(cd "$out" && pwd -P)
        python3 n64/tools/temple_ac_pacing.py prepare "$out" "$sim" "$out/fs/t1/level.bin" "$route" "$trace" "$tick" --room "${9:-AC}" --count "${10:-1152}"
        make -C "$out" -f "$mr64_repo/n64/engine/Makefile" VPATH="$mr64_repo/n64/engine" \
            FS_ROOT="$out/fs" BUILD_DIR="$out/obj" -j4 n4_ac_pacing.z64 >"$out/build.log" 2>&1
        python3 n64/tools/check_campaign_files.py "$out/fs/t1" "$out/obj/t1.dfs" "$out/n4_ac_pacing.z64" >"$out/files.json"
        printf '%s\n' "$profile" >"$out/renderer.txt"
        cpaktool format --size 32 "$out/seed.pak"
        cpaktool add "$out/seed.pak" "$out/notes/MR64.HB-TEMPLE.A"
        ;;
    run)
        run=$(mktemp -d "$out/run.XXXXXX")
        mkdir -p "$run/saves/Nintendo 64"
        pak="$run/saves/Nintendo 64/n4_ac_pacing.pak"
        cp "$out/seed.pak" "$pak"
        python3 scripts/n64/run_ares.py "$out/n4_ac_pacing.z64" "$run/ares" --timeout 240 \
            --save-memory --save-dir "$run/saves" --audio SDL --video-sync >"$run/result.json"
        cmp "$out/seed.pak" "$pak"
        python3 n64/tools/temple_ac_pacing.py check "$out" "$run/ares/log.txt" | tee "$run/pacing.json"
        ;;
    *) echo "Expected prepare or run" >&2; exit 2 ;;
esac
