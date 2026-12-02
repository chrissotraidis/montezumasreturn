#!/usr/bin/env bash
# Build a game-data-free control cartridge for emulator startup comparisons.
set -euo pipefail
source "$(dirname "$0")/env.sh"
out="$mr64_repo/build/n64/boot-entry"
src="$mr64_repo/n64/engine/tests/boot_entry"
title='MR64 CPU control'
if [[ ${1:-} == --vi-callback ]]; then
    case "${2:-}" in
        integer) float_callback=0 ;;
        float) float_callback=1 ;;
        *) echo "expected --vi-callback integer or --vi-callback float" >&2; exit 2 ;;
    esac
    out="$out/callback-$2"
    shift 2
    if (( $# > 1 )); then echo "expected at most one IPL3 header" >&2; exit 2; fi
    header=
    if (( $# )); then header="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"; fi
    mkdir -p "$out"
    # The chosen loader is a packaging input, so always relink the ROM.
    exec make -B -C "$out" -f "$src/Makefile" VPATH="$src" BUILD_DIR="$out/obj" \
        MR64_FLOAT_CALLBACK="$float_callback" N64_ROM_HEADER="$header" callback.z64
fi

if [[ ${1:-} == --video ]]; then
    shift
    out="$out/video"
    title='VI color bars'
    mkdir -p "$out"
    mips64-elf-gcc -march=vr4300 -mabi=32 -O2 -G0 -fno-pic -mno-abicalls -ffreestanding \
        -c "$src/bars.c" -o "$out/bars.o"
    mips64-elf-ld -T "$src/boot.ld" -o "$out/bars.elf" "$out/bars.o"
    elf="$out/bars.elf"
else
    mkdir -p "$out"
    mips64-elf-as -march=vr4300 -mabi=32 -o "$out/start.o" "$src/start.S"
    mips64-elf-ld -T "$src/boot.ld" -o "$out/entry.elf" "$out/start.o"
    elf="$out/entry.elf"
fi
args=()
if [[ $# == 1 ]]; then
    args+=(--header "$1")
elif [[ $# != 0 ]]; then
    echo "usage: bash scripts/n64/boot_entry.sh [--video | --vi-callback integer|float] [IPL3-header]" >&2
    exit 2
fi
n64tool ${args[@]+"${args[@]}"} --title "$title" --toc --output "$out/control.z64" --align 256 "$elf"
