#!/usr/bin/env bash
# Build the playable campaign entry and asset audit from one staged filesystem.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
cd "$mr64_repo"
export PATH="$mr64_repo/local/n64/venv/bin:$PATH"
if [[ -z ${SDKROOT:-} ]] && command -v xcrun >/dev/null; then
    export SDKROOT="$(xcrun --sdk macosx --show-sdk-path)"
fi
label="${1:-campaign-assets-$(date -u +%Y%m%d-%H%M%S)}"
[[ "$label" =~ ^[A-Za-z0-9][A-Za-z0-9._-]*$ ]] || { echo "Use a fresh build label" >&2; exit 2; }
layout=${2:-default}
case "$layout" in
    default) audit=n5_campaign_assets ;;
    boss-starts) audit=n5_campaign_boss_assets ;;
    *) echo "Choose default or boss-starts" >&2; exit 2 ;;
esac
case "${3:-}" in
    "") export MR64_RDP_COMPAT="${MR64_RDP_COMPAT:-0}" ;;
    standard) export MR64_RDP_COMPAT=0 ;;
    rdp-compat) export MR64_RDP_COMPAT=1 ;;
    *) echo "Choose standard or rdp-compat for the renderer." >&2; exit 2 ;;
esac
out="$mr64_repo/build/n64/campaign-assets/$label"
mkdir -p "$(dirname "$out")"
mkdir "$out"
mkdir "$out/staged"
export MR64_FS_ROOT="$out/staged" MR64_SCENE_LIGHTING=1 MR64_ROOM_LIGHTING=flat
export MR64_INCLUDE_TEST_RECORDINGS=0
for stage in t1 rec un water platter flingy t2 christ wood bonus{1..9}; do
    record=$(printf '%s' "$stage" | tr '[:lower:]' '[:upper:]')
    if [[ "$stage" == t1 ]]; then export MR64_FRONTEND_ASSETS=1; else export MR64_FRONTEND_ASSETS=0; fi
    MR64_ASSET_OUT="$out/converted/$stage" bash scripts/n64/assets.sh "$stage" "$record.LEV" >"$out/$stage.log" 2>&1
done
if [[ $layout == boss-starts ]]; then
    for stage in t1 rec un water platter flingy t2 christ wood; do
        record=$(printf '%s' "$stage" | tr '[:lower:]' '[:upper:]')
        MR64_FS_ROOT="$out/alternates" MR64_ASSET_OUT="$out/converted/${stage}x" MR64_FRONTEND_ASSETS=0 \
            bash scripts/n64/assets.sh "$stage" "${record}X.LEV" >"$out/${stage}x.log" 2>&1
        mv "$out/alternates/$stage" "$out/staged/${stage}x"
    done
fi
python3 n64/tools/campaign_map.py local/retail-us/DATA/main.wpr "$out"
"$N64_INST/bin/mksprite" --format RGBA16 --output "$out/staged/t1/menu" "$out/campaign-map.png" "$out/campaign-map-lair.png" "$out/cat.png" "$out/lair.png" "$out/campaign-map-dragonfly.png" "$out/dragonfly.png" "$out/campaign-map-monkey.png" "$out/monkey.png" "$out/campaign-map-circus.png" "$out/circus.png" "$out/campaign-map-spikes.png" "$out/spikes.png" "$out/campaign-map-rat.png" "$out/rat.png" "$out/campaign-map-halls.png" "$out/halls.png" >/dev/null
bash scripts/n64/finale_assets.sh "$out/staged/ending" > "$out/finale.log" 2>&1
# The SDK emits the ROM into make's working directory; keep concurrent builds independent.
make -C "$out" -f "$mr64_repo/n64/engine/Makefile" VPATH="$mr64_repo/n64/engine" \
    BUILD_DIR="$out/obj" FS_ROOT="$out/staged" -j8 "$audit.z64" n5_campaign_play.z64 >"$out/build.log" 2>&1
for image in "$out/$audit.z64" "$out/n5_campaign_play.z64"; do
    bytes=$(wc -c <"$image")
    (( bytes <= 64 * 1024 * 1024 )) || { echo "Cartridge exceeds 64 MiB: $image" >&2; exit 1; }
    shasum -a 256 "$image"
done
# Verify the finale is in the linked playable image as well as in staging.
for stream in FINAL.h264 FINAL.wav64; do
    dumpdfs -e "$out/n5_campaign_play.z64" "/ending/$stream" | cmp "$out/staged/ending/$stream" -
done
python3 n64/tools/check_campaign_files.py "$out/staged" "$out/obj/campaign.dfs" "$out/n5_campaign_play.z64" > "$out/cartridge-files.json"
music_check=(python3 n64/tools/check_campaign_music_assets.py "$out" local/retail-us/DATA)
if [[ $layout == boss-starts ]]; then music_check+=(--boss-starts); fi
"${music_check[@]}" > "$out/retail-room-music.json"
python3 scripts/n64/rom_order.py "$out/n5_campaign_play.z64" "$out/Campaign-Entry.n64"
if [[ "$MR64_RDP_COMPAT" == 1 ]]; then
    bash scripts/n64/launch_parallel_demo.sh --print-core-options > "$out/Campaign-Entry.opt"
    cp -p scripts/n64/launch_parallel_demo.sh "$out/Launch Campaign in RetroArch.command"
fi
