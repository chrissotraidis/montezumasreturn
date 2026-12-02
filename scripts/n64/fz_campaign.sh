#!/usr/bin/env bash
# Build the Mupen64Plus FZ compatibility campaign cartridge.
#
# usage: bash scripts/n64/fz_campaign.sh LABEL STAGED_DIR
#
# STAGED_DIR is the "staged" filesystem from an existing private campaign
# build (scripts/n64/campaign_assets.sh LABEL boss-starts rdp-compat).
# The script creates a private SDK prefix with the patched libdragon and a
# tiny3d copy rebuilt against it, then links n5_campaign_play.z64 into
# build/n64/campaign-assets/LABEL. The FZ loader sits behind libdragon's
# pre-signed IPL3 trampoline (scripts/n64/fz/ipl3_fz_trampoline.ld), so
# accurate emulators accept the boot checksum. Console behavior is untested.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
cd "$mr64_repo"
label=${1:?label}; staged=${2:?staged directory}
[[ $label =~ ^[A-Za-z0-9][A-Za-z0-9._-]*$ ]] || { echo "Use a fresh label" >&2; exit 2; }
[[ -d $staged/t1 ]] || { echo "Missing staged campaign filesystem: $staged" >&2; exit 2; }
staged=$(cd "$staged" && pwd)
sdk="$mr64_repo/build/n64/fz-sdk"
patch="$mr64_repo/scripts/n64/fz/libdragon-fz.patch"
rev=$(python3 -c 'import json;print(json.load(open("third_party/deps.lock.json"))["libdragon"]["revision"])')
t3d_rev=$(python3 -c 'import json;print(json.load(open("third_party/deps.lock.json"))["tiny3d"]["revision"])')
export SDKROOT="${SDKROOT:-$(xcrun --sdk macosx --show-sdk-path)}"
# The stamp names both the libdragon revision and the patch contents, so an
# updated patch rebuilds the SDK. "pm1": built with checkout-independent paths.
stamp="$sdk/stamp-$rev-$(shasum -a 256 "$patch" | cut -c1-12)-pm1"
prefix_cc="$mr64_repo/scripts/n64/fz/prefix_map_cc.sh"
export MR64_FZ_SDK="$sdk" MR64_FZ_REPO="$mr64_repo"

if [[ ! -f $stamp ]]; then
    mkdir -p "$sdk"
    [[ -d $sdk/libdragon ]] || git -C ref/libdragon worktree add --detach "$sdk/libdragon" "$rev"
    # Reapply the current patch from a clean tree.
    git -C "$sdk/libdragon" checkout -q -- . && git -C "$sdk/libdragon" clean -qfd
    git -C "$sdk/libdragon" apply "$patch"
    [[ -d $sdk/inst ]] || cp -Rp "$N64_INST" "$sdk/inst"
    ( export N64_INST="$sdk/inst" PATH="$sdk/inst/bin:$mr64_repo/local/n64/venv/bin:$PATH"
      make -C "$sdk/libdragon/boot" -B PROD=1 >/dev/null
      ( cd "$sdk/libdragon/boot" && xxd -i bin/ipl3_prod.z64 | sed 's/bin_ipl3_prod_z64/default_ipl3/' >../tools/ipl3.h )
      make -C "$sdk/libdragon" -B -j8 CCACHE="$prefix_cc" install tools-install >"$sdk/sdk-build.log" 2>&1 )
    [[ $(git -C ref/tiny3d rev-parse HEAD) == "$t3d_rev" ]] || { echo "ref/tiny3d is not at $t3d_rev" >&2; exit 1; }
    rsync -a --delete --exclude build --exclude .git ref/tiny3d/ "$sdk/tiny3d/"
    N64_INST="$sdk/inst" PATH="$sdk/inst/bin:$PATH" make -C "$sdk/tiny3d" -B -j8 CCACHE="$prefix_cc" >"$sdk/t3d-build.log" 2>&1
    touch "$stamp"
fi

header="$sdk/libdragon/boot/bin/ipl3_fztramp.z64"
( export N64_INST="$sdk/inst" PATH="$sdk/inst/bin:$PATH"
  make -C "$sdk/libdragon/boot" -B PROD=1 IPL3_ROM=bin/ipl3_fztramp.z64 \
      IPL3_LDSCRIPT="$mr64_repo/scripts/n64/fz/ipl3_fz_trampoline.ld" \
      OBJS="build/ipl3.o build/minidragon.o build/rdram.o build/ique_trampoline.o build/entropy.o build/cleanup.o build/loader.o build/boot_trampoline.o" \
      >"$sdk/ipl3-fztramp.log" 2>&1 )

out="$mr64_repo/build/n64/campaign-assets/$label"
mkdir -p "$(dirname "$out")"; mkdir "$out"
export N64_INST="$sdk/inst" T3D_INST="$sdk/tiny3d" PATH="$sdk/inst/bin:$mr64_repo/local/n64/venv/bin:$PATH"
export MR64_FZ_SDK="$sdk" MR64_FZ_REPO="$mr64_repo"
# MR64_PLAYER_OPENING=1 matches the release campaign (Max's visible body).
# CCACHE inserts checkout-independent path maps (scripts/n64/fz/prefix_map_cc.sh).
MR64_PLAYER_OPENING="${MR64_PLAYER_OPENING:-1}" \
MR64_RDP_COMPAT=1 MR64_SCENE_LIGHTING=1 MR64_ROOM_LIGHTING=flat MR64_INCLUDE_TEST_RECORDINGS=0 \
    make -C "$out" -f "$mr64_repo/n64/engine/Makefile" VPATH="$mr64_repo/n64/engine" \
    BUILD_DIR="$out/obj" FS_ROOT="$staged" N64_ROM_HEADER="$header" N64_ROM_ELFCOMPRESS=0 \
    CCACHE="$mr64_repo/scripts/n64/fz/prefix_map_cc.sh" \
    -j8 n5_campaign_play.z64 >"$out/build.log" 2>&1
cp "$out/n5_campaign_play.z64" "$out/Campaign-FZ.z64"
shasum -a 256 "$out/Campaign-FZ.z64"
