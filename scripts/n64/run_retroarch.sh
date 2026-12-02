#!/usr/bin/env bash
# Run an N64 test ROM in RetroArch with an isolated configuration and save a
# screenshot after a number of frames. Default to Vulkan/ParaLLEl RDP and
# low-level ParaLLEl RSP for Tiny3D. Installed app architecture and available
# video backends vary; retain the actual runtime/core logs with each proof.
# Usage: scripts/n64/run_retroarch.sh <rom> <core: parallel_n64|mupen64plus_next> <frames> <new dir>
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
rom="$(cd "$(dirname "$1")" && pwd -P)/$(basename "$1")"
core="$2"; frames="$3"; out="$4"
retroarch="${MR64_RETROARCH:-/Applications/RetroArch.app/Contents/MacOS/RetroArch}"
dylib="$mr64_repo/local/n64/cores/${core}_libretro.dylib"
[[ -f $dylib ]] || { echo "Missing core $dylib" >&2; exit 1; }
mkdir -p "$(dirname "$out")"
mkdir "$out"
out="$(cd "$out" && pwd -P)"
shasum -a 256 "$rom" "$dylib" > "$out/hashes.txt"
"$retroarch" --version > "$out/version.txt" 2>&1
cat >"$out/retroarch.cfg" <<CFG
config_save_on_exit = "false"
rgui_config_directory = "$out/config"
global_core_options = "true"
core_options_path = "$out/core-options.cfg"
screenshot_directory = "$out"
savefile_directory = "$out"
savestate_directory = "$out"
audio_enable = "false"
microphone_enable = "false"
history_list_enable = "false"
system_directory = "$out"
video_driver = "${MR64_RA_VIDEO:-vulkan}"
menu_driver = "ozone"
menu_pause_libretro = "false"
pause_nonactive = "false"
video_fullscreen = "false"
CFG
cat >"$out/core-options.cfg" <<CFG
parallel-n64-gfxplugin = "${MR64_RA_RDP:-parallel}"
parallel-n64-rspplugin = "parallel"
parallel-n64-cpucore = "${MR64_RA_CPU:-dynamic_recompiler}"
# The option value names the Expansion Pak itself despite its historical key.
parallel-n64-disable_expmem = "enabled"
mupen64plus-rdp-plugin = "${MR64_RA_RDP:-parallel}"
mupen64plus-rsp-plugin = "parallel"
mupen64plus-cpucore = "${MR64_RA_CPU:-cached_interpreter}"
mupen64plus-ForceDisableExtraMem = "False"
CFG
# MR64_RA_OPTIONS names an extra core-options file, such as the shipped
# per-game profile, whose lines override the defaults above.
if [[ -n ${MR64_RA_OPTIONS:-} ]]; then cat "$MR64_RA_OPTIONS" >>"$out/core-options.cfg"; fi
set +e
python3 - "$retroarch" --config "$out/retroarch.cfg" -L "$dylib" --max-frames="$frames" --max-frames-ss \
    --max-frames-ss-path="$out/frame-$frames.png" --verbose "$rom" >"$out/log.txt" 2>&1 <<'PYRUN'
import os, subprocess, sys
try:
    result = subprocess.run(sys.argv[1:], timeout=float(os.environ.get('MR64_RA_TIMEOUT', '180')))
    sys.exit(result.returncode if result.returncode >= 0 else 128 - result.returncode)
except subprocess.TimeoutExpired:
    print('MR64 secondary timeout: terminated this isolated process', flush=True)
    sys.exit(124)
PYRUN
status=$?
set -e
if [[ $status != 0 ]]; then exit "$status"; fi
if [[ ! -s "$out/frame-$frames.png" ]]; then
    echo "RetroArch exited without the requested frame" >&2
    exit 1
fi
ls "$out/frame-$frames.png"
