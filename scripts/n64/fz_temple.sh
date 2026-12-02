#!/usr/bin/env bash
# Build the standalone Temple demo as a Mupen64Plus FZ compatibility cartridge.
#
# usage: bash scripts/n64/fz_temple.sh LABEL DEMO_DIR
#
# DEMO_DIR is an existing private Temple build made by
#   bash scripts/n64/demo.sh LABEL rdp-compat
# whose fs/ directory holds the Temple data. The FZ SDK, patched libdragon and
# signed IPL3 trampoline come from scripts/n64/fz_campaign.sh, which this script
# reuses; run it once first, or let this script build the SDK the same way.
# Output: build/n64/demo/LABEL/Temple-FZ.z64. Emulator-only; console untested.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
cd "$mr64_repo"
label=${1:?label}; demo=${2:?Temple demo directory}
[[ $label =~ ^[A-Za-z0-9][A-Za-z0-9._-]*$ ]] || { echo "Use a fresh label" >&2; exit 2; }
[[ -d $demo/fs/t1 ]] || { echo "Missing Temple filesystem: $demo/fs/t1" >&2; exit 2; }
demo=$(cd "$demo" && pwd)
sdk="$mr64_repo/build/n64/fz-sdk"
header="$sdk/libdragon/boot/bin/ipl3_fztramp.z64"
rev=$(python3 -c 'import json;print(json.load(open("third_party/deps.lock.json"))["libdragon"]["revision"])')
stamp="$sdk/stamp-$rev-$(shasum -a 256 scripts/n64/fz/libdragon-fz.patch | cut -c1-12)-pm1"
if [[ ! -f $stamp || ! -f $header ]]; then
    echo "Build the FZ SDK first: bash scripts/n64/fz_campaign.sh LABEL STAGED_DIR" >&2
    exit 2
fi
export SDKROOT="${SDKROOT:-$(xcrun --sdk macosx --show-sdk-path)}"
out="$mr64_repo/build/n64/demo/$label"
[[ ! -e $out ]] || { echo "Existing build preserved; choose a fresh label: $out" >&2; exit 2; }
mkdir -p "$(dirname "$out")"; mkdir "$out"
# N64_ROM_ELFCOMPRESS=0: an uncompressed program needs no decompressor. The
# IPL3 otherwise copies one onto its stack and calls it there, and FZ's
# dynamic recompiler crashes compiling code on the stack (every built-in FZ
# profile uses that recompiler).
export N64_INST="$sdk/inst" T3D_INST="$sdk/tiny3d" PATH="$sdk/inst/bin:$mr64_repo/local/n64/venv/bin:$PATH"
export MR64_FZ_SDK="$sdk" MR64_FZ_REPO="$mr64_repo"
# MR64_PLAYER_OPENING=1 matches the release Temple (Max's visible body and
# opening animations); export MR64_PLAYER_OPENING=0 to build without it.
# CCACHE inserts checkout-independent path maps (scripts/n64/fz/prefix_map_cc.sh).
MR64_PLAYER_OPENING="${MR64_PLAYER_OPENING:-1}" \
MR64_RDP_COMPAT=1 MR64_SCENE_LIGHTING=1 MR64_ROOM_LIGHTING=flat MR64_INCLUDE_TEST_RECORDINGS=0 \
    make -C "$out" -f "$mr64_repo/n64/engine/Makefile" VPATH="$mr64_repo/n64/engine" \
    BUILD_DIR="$out/obj" FS_ROOT="$demo/fs" N64_ROM_HEADER="$header" N64_ROM_ELFCOMPRESS=0 \
    CCACHE="$mr64_repo/scripts/n64/fz/prefix_map_cc.sh" \
    -j8 n4_play.z64 >"$out/build.log" 2>&1
mv "$out/n4_play.z64" "$out/Temple-FZ.z64"
python3 n64/tools/check_campaign_files.py "$demo/fs/t1" "$out/obj/t1.dfs" "$out/Temple-FZ.z64" > "$out/cartridge-files.json"
shasum -a 256 "$out/Temple-FZ.z64"
