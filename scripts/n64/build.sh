#!/usr/bin/env bash
# Build Tiny3D (once) and every N64 test ROM into build/n64/rom.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
[[ -x "$N64_INST/bin/mips64-elf-gcc" ]] || { echo "Missing toolchain; run scripts/n64/doctor.sh" >&2; exit 1; }
[[ -f "$T3D_INST/build/libt3d.a" ]] || make -C "$T3D_INST" -j8 >/dev/null
make -C "$mr64_repo/n64/engine" -j8 "$@"
mkdir -p "$mr64_rom_dir"
shopt -s nullglob
for rom in "$mr64_repo"/n64/engine/*.z64; do mv -f "$rom" "$mr64_rom_dir/"; done
ls -l "$mr64_rom_dir"
