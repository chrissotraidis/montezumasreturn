#!/usr/bin/env bash
# Build the full-length finale diagnostic beside a private copy of the campaign.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
assets="$(cd "${1:?supply the directory built by campaign_assets.sh}/staged" && pwd -P)"
label="${2:-ending-$(date -u +%Y%m%d-%H%M%S)}"
[[ "$label" =~ ^[A-Za-z0-9][A-Za-z0-9._-]*$ ]] || exit 2
cd "$mr64_repo"
out="$mr64_repo/build/n64/campaign/$label"
mkdir -p "$(dirname "$out")"
mkdir "$out"
cp -R "$assets" "$out/fs"
mkdir "$out/fs/ending"
videoconv64 --codec h264 --width 320 --fps 15 --quality 85 --profile none --quick \
    --ffmpeg-opts "-threads 1" --audio-parms 22050,2 --no-progress -o "$out/fs/ending" "$mr64_repo/local/retail-us/VIDEO/FINAL.SMK"
make -C "$out" -f "$mr64_repo/n64/engine/Makefile" VPATH="$mr64_repo/n64/engine" \
    FS_ROOT="$out/fs" BUILD_DIR="$out/obj" -j4 n5_campaign_ending.z64 >"$out/build.log" 2>&1
bytes=$(wc -c <"$out/n5_campaign_ending.z64")
(( bytes <= 64 * 1024 * 1024 ))
shasum -a 256 "$out/n5_campaign_ending.z64"
