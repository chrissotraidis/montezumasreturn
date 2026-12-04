#!/usr/bin/env bash
# Verify build dependencies. By default also check the local ares playtest setup.
set -uo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
case "${1:-}" in
    ""|--build-only) ;;
    *) echo "Usage: $0 [--build-only]" >&2; exit 2 ;;
esac
missing=0
check() {
    local label=$1 hint=$2
    shift 2
    if "$@" >/dev/null 2>&1; then
        printf 'ok      %s\n' "$label"
    else
        printf 'MISSING %s (%s)\n' "$label" "$hint"
        missing=1
    fi
}
check "mips64-elf-gcc" "build the SDK as described in docs/N64_DEMO.md" test -x "$N64_INST/bin/mips64-elf-gcc"
check "libdragon" "make -C ref/libdragon install tools-install with N64_INST set" test -f "$N64_INST/mips64-elf/lib/libdragon.a"
for tool in mkfont audioconv64; do
    check "$tool" "make -C ref/libdragon tools-install with N64_INST set" test -x "$N64_INST/bin/$tool"
done
for font in Lato abaddon; do
    check "$font font" "bash scripts/n64/setup_demo.sh" test -f "$mr64_repo/ref/libdragon/examples/fontgallery/assets/$font.ttf"
done
for asset in tsf/tsf.h soundfonts/generaluser-gs/GeneralUser-GS.sf2; do
    check "$asset" "bash scripts/n64/setup_demo.sh" test -f "$mr64_repo/local/tools/recomp-toolkit/third_party/$asset"
done
check "Tiny3D" "bash scripts/n64/setup_demo.sh" test -f "$T3D_INST/t3d.mk"
check "LLVM address resolver" "brew install llvm@20 or set MR64_LLVM_ADDR2LINE" \
    python3 "$mr64_repo/scripts/n64/production_symbols.py" --check
check "Pillow" "bash scripts/n64/setup_demo.sh and activate local/n64/venv" python3 -c 'import PIL'
check "disc" "see docs/INPUTS.md" test -f "$mr64_repo/local/retail-us/DATA/t1.wpr"
if [[ ${1:-} != --build-only ]]; then
    check "ares" "brew install --cask ares-emulator" test -x "$mr64_ares"
    [[ ! -x "$mr64_ares" ]] || "$mr64_ares" --version
fi
[[ ! -x "$N64_INST/bin/mips64-elf-gcc" ]] || "$N64_INST/bin/mips64-elf-gcc" --version | head -1
for repo in "$mr64_repo/ref/libdragon" "$T3D_INST"; do
    [[ -d "$repo/.git" ]] && printf '%s %s\n' "$(basename "$repo")" "$(git -C "$repo" rev-parse --short HEAD)"
done
exit "$missing"
