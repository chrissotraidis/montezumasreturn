#!/usr/bin/env bash
# Run an N64 test ROM in RetroArch with an isolated configuration and save a
# screenshot after a number of frames. The Homebrew RetroArch is an x86_64
# build without Vulkan, so RDP emulation uses the angrylion software renderer
# (ParaLLEl-N64) or GLideN64 (Mupen64Plus-Next); the RSP stays low-level
# (ParaLLEl RSP), which Tiny3D's microcode needs.
# Usage: scripts/n64/run_retroarch.sh <rom> <core: parallel_n64|mupen64plus_next> <frames> <new dir>
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
rom="$(cd "$(dirname "$1")" && pwd -P)/$(basename "$1")"
core="$2"; frames="$3"; out="$4"
retroarch="${MR64_RETROARCH:-/Applications/RetroArch.app/Contents/MacOS/RetroArch}"
dylib="$mr64_repo/local/n64/cores/${core}_libretro.dylib"
[[ -f $dylib ]] || { echo "Missing core $dylib" >&2; exit 1; }
mkdir -p "$out"
out="$(cd "$out" && pwd -P)"
cat >"$out/retroarch.cfg" <<CFG
config_save_on_exit = "false"
core_options_path = "$out/core-options.cfg"
screenshot_directory = "$out"
savefile_directory = "$out"
savestate_directory = "$out"
audio_driver = "null"
video_driver = "${MR64_RA_VIDEO:-vulkan}"
menu_driver = "null"
pause_nonactive = "false"
video_fullscreen = "false"
CFG
cat >"$out/core-options.cfg" <<CFG
parallel-n64-gfxplugin = "${MR64_RA_RDP:-parallel}"
parallel-n64-rspplugin = "parallel"
parallel-n64-disable_expmem = "disabled"
mupen64plus-rdp-plugin = "${MR64_RA_RDP:-parallel}"
mupen64plus-rsp-plugin = "parallel"
mupen64plus-ForceDisableExtraMem = "False"
CFG
set +e
"$retroarch" --config "$out/retroarch.cfg" -L "$dylib" --max-frames="$frames" --max-frames-ss \
    --max-frames-ss-path="$out/frame-$frames.png" --verbose "$rom" >"$out/log.txt" 2>&1
status=$?
set -e
ls "$out"/*.png 2>/dev/null || echo "no screenshot"
exit $status
