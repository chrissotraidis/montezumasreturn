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
# Older staged campaigns predate the finale. Preserve their build path.
if [[ ! -d "$out/fs/ending" ]]; then
    bash scripts/n64/finale_assets.sh "$out/fs/ending"
fi
test -s "$out/fs/ending/FINAL.h264"
test -s "$out/fs/ending/FINAL.wav64"
make -C "$out" -f "$mr64_repo/n64/engine/Makefile" VPATH="$mr64_repo/n64/engine" \
    FS_ROOT="$out/fs" BUILD_DIR="$out/obj" -j4 n5_campaign_ending.z64 >"$out/build.log" 2>&1
bytes=$(wc -c <"$out/n5_campaign_ending.z64")
(( bytes <= 64 * 1024 * 1024 ))
shasum -a 256 "$out/n5_campaign_ending.z64"
