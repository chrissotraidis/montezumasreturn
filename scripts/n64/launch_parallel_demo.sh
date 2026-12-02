#!/usr/bin/env bash
# Installed beside an interactive Temple or campaign compatibility cartridge.
set -euo pipefail
core_options() {
cat <<'CFG'
parallel-n64-gfxplugin = "angrylion"
parallel-n64-rspplugin = "cxd4"
parallel-n64-cpucore = "cached_interpreter"
parallel-n64-disable_expmem = "enabled"
parallel-n64-pak1 = "memory"
parallel-n64-angrylion-multithread = "off"
CFG
}
if [[ ${1:-} == --print-core-options ]]; then
    core_options
    exit 0
fi
demo_dir="$(cd -- "$(dirname -- "$0")" && pwd -P)"
rom="$demo_dir/Temple-Demo.z64"
if [[ ! -f "$rom" && -f "$demo_dir/n5_campaign_play.z64" ]]; then
    rom="$demo_dir/n5_campaign_play.z64"
fi
retroarch="${MR64_RETROARCH:-/Applications/RetroArch.app/Contents/MacOS/RetroArch}"
core="${MR64_PARALLEL_CORE:-}"
if [[ -z "$core" ]]; then
    for candidate in "$HOME/Library/Application Support/RetroArch/cores" "$HOME/Documents/RetroArch/cores"; do
        if [[ -f "$candidate/parallel_n64_libretro.dylib" ]]; then core="$candidate/parallel_n64_libretro.dylib"; break; fi
    done
fi
# A local review or fresh project build can reuse the installed private SDK core.
parent="$demo_dir"
while [[ -z "$core" && "$parent" != / ]]; do
    candidate="$parent/local/n64/cores/parallel_n64_libretro.dylib"
    if [[ -f "$candidate" ]]; then core="$candidate"; fi
    parent="$(dirname -- "$parent")"
done
[[ -f "$rom" ]] || { echo "Place this launcher beside Temple-Demo.z64 or n5_campaign_play.z64." >&2; exit 1; }
[[ -x "$retroarch" ]] || { echo "Set MR64_RETROARCH to the RetroArch executable." >&2; exit 1; }
[[ -f "$core" ]] || { echo "Set MR64_PARALLEL_CORE to the installed ParaLLEl-N64 libretro core." >&2; exit 1; }
session="$demo_dir/retroarch-session"
mkdir -p "$session/config" "$session/saves" "$session/states" "$session/screenshots"
cd "$session"
core_options >core-options.cfg
cat >temple.cfg <<CFG
config_save_on_exit = "false"
rgui_config_directory = "$session/config"
global_core_options = "true"
core_options_path = "$session/core-options.cfg"
savefile_directory = "$session/saves"
savestate_directory = "$session/states"
screenshot_directory = "$session/screenshots"
system_directory = "$session"
auto_overrides_enable = "false"
auto_remaps_enable = "false"
savestate_auto_save = "false"
savestate_auto_load = "false"
history_list_enable = "false"
microphone_enable = "false"
video_driver = "vulkan"
video_fullscreen = "false"
video_window_auto_width_max = "640"
video_window_auto_height_max = "480"
pause_nonactive = "false"
autosave_interval = "5"
input_player1_start = "enter"
input_player1_l = "q"
input_player1_a = "x"
input_exit_emulator = "escape"
quit_press_twice = "false"
CFG
exec "$retroarch" -c "$session/temple.cfg" -L "$core" "$rom"
