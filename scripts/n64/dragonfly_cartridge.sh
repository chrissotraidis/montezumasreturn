#!/usr/bin/env bash
# Prepare a standalone player ROM and independent instrumented replay from a completed host route.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
cd "$mr64_repo"
action=${1:?build or verify}
layout=${2:?normal, pearls, arc, dome, perfect or alternate}
host=${3:?host-finish, host-pearls, host-arc, host-dome, host-perfect or host-swarm output directory}
out=${4:?private cartridge output directory}
[[ $host = /* ]] || host="$mr64_repo/$host"
[[ $out = /* ]] || out="$mr64_repo/$out"
case $layout in
    perfect|dome|arc|pearls|normal) stage=WATER; label=Dragonfly-Dungeon; profile=() ;;
    alternate) stage=WATERX; label=Dragonfly-Dungeon-Boss; profile=(--dragonfly-drain-prefix) ;;
    *) exit 2 ;;
esac
case $action in
    build)
        mkdir "$out"
        export MR64_FS_ROOT="$out/fs" MR64_ASSET_OUT="$out/assets" MR64_FRONTEND_ASSETS=1
        export MR64_INCLUDE_TEST_RECORDINGS=0 MR64_SCENE_LIGHTING=1 MR64_ROOM_LIGHTING=flat MR64_DRAGONFLY_DRAIN_PROBE=0
        # Max's playable body (release campaign) needs the player assets here too.
        if [[ ${MR64_PLAYER_OPENING:-0} == 1 ]]; then export MR64_STANDALONE_PLAYER_ASSETS=1; fi
        bash scripts/n64/assets.sh water "$stage.LEV" >"$out/assets.log"
        diff -qr "$host/fs/water" "$out/fs/water" -x menu -x player
        mv "$out/fs/water" "$out/fs/t1"
        probe=finish
        if [[ $layout == pearls || $layout == arc || $layout == dome || $layout == perfect ]]; then probe=collection; fi
        for target in play "$probe"; do
            name="$label"
            if [[ $target = "$probe" ]]; then
                cp "$host/input.bin" "$out/fs/t1/temple.bin"
                name=route
            fi
            make -C "$out" -f "$mr64_repo/n64/engine/Makefile" VPATH="$mr64_repo/n64/engine" -j6 BUILD_DIR="$out/$target-obj" FS_ROOT="$out/fs" "n5_dragonfly_$target.z64" >"$out/$target.log"
            mv "$out/n5_dragonfly_$target.z64" "$out/$name.z64"
            python3 scripts/n64/rom_order.py "$out/$name.z64" "$out/$name.n64"
        done
        (cd "$out" && shasum -a 256 ./*.n64 ./*.z64) >"$out/SHA256SUMS"
        ;;
    verify)
        log="${5:-$out/ares/log.txt}"
        python3 n64/tools/campaign_log.py "$log" "$out/rom.csv" "$out/rom-entities.csv"
        status=0
        if [[ $layout == pearls || $layout == arc || $layout == dome || $layout == perfect ]]; then
            python3 n64/tools/check_dragonfly_inventory.py "$layout" "$host/host.csv" "$host/host.log" >"$out/collection.json"
            score=39000
            if [[ $layout == arc ]]; then score=40500; fi
            if [[ $layout == dome ]]; then score=44000; fi
            if [[ $layout == perfect ]]; then score=54500; fi
            if ! grep -Fxq "MR64 Dragonfly defeated_mask=1ff room=WATEND score=$score lives=1 deaths=2" "$log"; then
                echo "Missing normal Dragonfly collection and boss exit" >&2
                status=1
            fi
        fi
        python3 n64/tools/compare_replay.py "$host/host.csv" "$out/rom.csv" >"$out/parity.json" || status=1
        python3 n64/tools/check_audio_counters.py "$log" >"$out/audio.json" || status=1
        python3 n64/tools/check_residency.py "$host/assets" "$log" >"$out/residency.json" || status=1
        python3 n64/tools/av_log.py "$log" "$out/captures" >"$out/av.json" || status=1
        if [[ -n ${6:-} ]]; then
            [[ $layout != alternate ]] || { echo "WENTER comparison requires the normal layout" >&2; exit 2; }
            python3 n64/tools/check_dragonfly_opening_view.py "$6" "$out/captures/opening.png" >"$out/opening-view.json" || status=1
        fi
        python3 n64/tools/check_profile.py "$log" ${profile[@]+"${profile[@]}"} --completion 'ok Dragonfly boss and exit' >"$out/profile.json" || status=1
        exit "$status"
        ;;
    *) exit 2 ;;
esac
