#!/usr/bin/env bash
# Report what the N64 build needs and what is present. Exits 1 if anything is missing.
set -uo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
missing=0
check() { if eval "$2" >/dev/null 2>&1; then printf 'ok      %s\n' "$1"; else printf 'MISSING %s (%s)\n' "$1" "$3"; missing=1; fi; }
check "mips64-elf-gcc" "[[ -x $N64_INST/bin/mips64-elf-gcc ]]" \
    "N64_INST=$N64_INST BUILD_PATH=build/n64/toolchain-build ref/libdragon/tools/build-toolchain.sh"
check "libdragon" "[[ -f $N64_INST/mips64-elf/lib/libdragon.a ]]" \
    "make -C ref/libdragon install tools-install with N64_INST set"
check "mkfont" "[[ -x $N64_INST/bin/mkfont ]]" "make -C ref/libdragon tools-install with N64_INST set"
check "menu fonts" "[[ -f $mr64_repo/ref/libdragon/examples/fontgallery/assets/Lato.ttf && -f $mr64_repo/ref/libdragon/examples/fontgallery/assets/abaddon.ttf ]]" "bash scripts/n64/setup_demo.sh"
check "audioconv64" "[[ -x $N64_INST/bin/audioconv64 ]]" "make -C ref/libdragon tools-install with N64_INST set"
check "TinySoundFont and bank" "[[ -f $mr64_repo/local/tools/recomp-toolkit/third_party/tsf/tsf.h && -f $mr64_repo/local/tools/recomp-toolkit/third_party/soundfonts/generaluser-gs/GeneralUser-GS.sf2 ]]" \
    "run scripts/build_native.sh to restore the pinned toolkit"
check "Tiny3D" "[[ -f $T3D_INST/t3d.mk ]]" "git clone https://github.com/HailToDodongo/tiny3d ref/tiny3d"
check "ares" "[[ -x $mr64_ares ]]" "brew install --cask ares-emulator"
check "Pillow" "python3 -c 'import PIL'" "python3 -m pip install Pillow"
check "disc" "[[ -f $mr64_repo/local/retail-us/DATA/t1.wpr ]]" "see docs/INPUTS.md"
[[ -x $N64_INST/bin/mips64-elf-gcc ]] && "$N64_INST/bin/mips64-elf-gcc" --version | head -1
for repo in "$mr64_repo/ref/libdragon" "$T3D_INST"; do
    [[ -d $repo/.git ]] && printf '%s %s\n' "$(basename "$repo")" "$(git -C "$repo" rev-parse --short HEAD)"
done
[[ -x $mr64_ares ]] && "$mr64_ares" --version 2>/dev/null | head -1
exit $missing
