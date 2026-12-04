#!/usr/bin/env bash
# Build the private Temple and full-campaign cartridge package from PadMint's verified disc.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
disc=${1:?expected ISO}
output=${2:?expected output ZIP}
jobs=${3:?expected job count}
# PadMint supplies absolute paths. Direct callers can use their current directory.
case "$disc" in /*) ;; *) disc="$PWD/$disc" ;; esac
case "$output" in /*) ;; *) output="$PWD/$output" ;; esac
if [[ -e "$output" || -L "$output" ]]; then
    echo "Output already exists: $output. Choose a fresh ZIP path." >&2
    exit 1
fi
# GNU make splits SDK include paths. Resolve an installed SDK before invoking it.
if [[ -d "$N64_INST" ]]; then N64_INST=$(cd "$N64_INST" && pwd -P); fi
if [[ "$mr64_repo" =~ [[:space:]] || "$N64_INST" =~ [[:space:]] || "$T3D_INST" =~ [[:space:]] ]]; then
    echo "Use a checkout and N64 SDK path without spaces. The ISO and output ZIP may live anywhere." >&2
    exit 1
fi
cd "$mr64_repo"
export SDKROOT="${SDKROOT:-$(xcrun --sdk macosx --show-sdk-path)}"
python3.13 scripts/n64/production_symbols.py --check >/dev/null
python3.13 scripts/inventory_inputs.py --iso "$disc" --extract local/retail-us >/dev/null
bash scripts/n64/setup_demo.sh
export PATH="$mr64_repo/local/n64/venv/bin:$PATH"
mkdir -p build/n64
if [[ ! -x "$N64_INST/bin/mips64-elf-gcc" ]]; then
    JOBS="$jobs" BUILD_PATH="$(mktemp -d "$mr64_repo/build/n64/toolchain.XXXXXX")" bash ref/libdragon/tools/build-toolchain.sh
fi
if [[ ! -f "$N64_INST/mips64-elf/lib/libdragon.a" || ! -x "$N64_INST/bin/mkdfs" ]]; then
    make -C ref/libdragon -j"$jobs" install tools-install
fi
if [[ ! -f "$T3D_INST/build/libt3d.a" || ! -f "$N64_INST/mips64-elf/lib/libt3d.a" ]]; then
    make -C "$T3D_INST" -j"$jobs" install
fi
run=$(mktemp -d "$mr64_repo/build/n64/padmint.XXXXXX")
label=$(basename "$run")
export MR64_PLAYER_OPENING=1 MR64_TEMPLE_AUTHORED_CONTACTS=1
bash scripts/n64/demo.sh "$label" rdp-compat
bash scripts/n64/campaign_assets.sh "$label" boss-starts rdp-compat
temple="$mr64_repo/build/n64/demo/$label"
campaign="$mr64_repo/build/n64/campaign-assets/$label"
bash scripts/n64/fz_campaign.sh "$label-fz" "$campaign/staged"
bash scripts/n64/fz_temple.sh "$label-fz" "$temple"
mkdir -p "$(dirname "$output")"
python3 scripts/n64/package_android.py "$temple" "$campaign" "$output" \
    --fz "$campaign-fz" --fz-temple "$temple-fz"
