#!/usr/bin/env bash
# Build a game-data-free control cartridge for emulator startup comparisons.
set -euo pipefail
source "$(dirname "$0")/env.sh"
out="$mr64_repo/build/n64/boot-entry"
src="$mr64_repo/n64/engine/tests/boot_entry"
mkdir -p "$out"
mips64-elf-as -march=vr4300 -mabi=32 -o "$out/start.o" "$src/start.S"
mips64-elf-ld -T "$src/boot.ld" -o "$out/entry.elf" "$out/start.o"
args=()
if [[ $# == 1 ]]; then
    args+=(--header "$1")
elif [[ $# != 0 ]]; then
    echo "usage: bash scripts/n64/boot_entry.sh [IPL3-header]" >&2
    exit 2
fi
n64tool ${args[@]+"${args[@]}"} --title 'MR64 CPU control' --toc --output "$out/control.z64" --align 256 "$out/entry.elf"
