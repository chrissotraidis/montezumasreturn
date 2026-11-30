#!/usr/bin/env bash
# Drive the ordinary interactive game through its fixed-clock finish and restart.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
demo="$(cd "${1:?supply the directory built by demo.sh}" && pwd -P)"
label="${2:-live-finish-$(date -u +%Y%m%d-%H%M%S)}"
[[ "$label" =~ ^[A-Za-z0-9][A-Za-z0-9._-]*$ ]] || { echo "Use a fresh build label" >&2; exit 2; }
entities=SOUTHBRIDGE,NORTHBRIDGE
max_ticks=40000
case "${3:-ordinary}" in
    ordinary) fixture=fixtures.temple_live_finish; target=n4_live_finish; options=() ;;
    treasure-room) fixture=fixtures.temple_treasure_room; target=n4_treasure_finish; options=(--treasure-room) ;;
    entrance-treasure) fixture=fixtures.temple_entrance_treasure; target=n4_entrance_treasure_finish; options=(--entrance-treasure) ;;
    perfect) max_ticks=100000; entities+=,SECGEO,GGEM; fixture=fixtures.temple_perfect; target=n4_perfect_finish; options=(--perfect-temple --check-perfect-frame) ;;
    lift-gems) entities+=,SECGEO,GGEM; fixture=fixtures.temple_lift_gems; target=n4_lift_gems_finish; options=(--lift-gems) ;;
    james-handle) entities+=,SECGEO,GGEM; fixture=fixtures.temple_james_handle; target=n4_james_finish; options=(--james-handle) ;;
    *) echo "Choose ordinary, treasure-room, entrance-treasure, james-handle, lift-gems or perfect" >&2; exit 2 ;;
esac
cd "$mr64_repo"
out="$mr64_repo/build/n64/campaign/$label"
mkdir -p "$(dirname "$out")"
mkdir "$out"
cp -R "$demo/fs" "$out/fs"
export PATH="$mr64_repo/local/n64/venv/bin:$PATH"
assets="$out/fs/t1"
if [[ -d "$assets/player" ]]; then export MR64_PLAYER_OPENING=1; fi
if [[ -f "$demo/Temple-Demo.opt" ]]; then export MR64_RDP_COMPAT=1; fi
if [[ $fixture == fixtures.temple_perfect ]]; then
    planes=
    if [[ -f "$demo/assets/manifest.json" ]]; then
        planes=$(python3 -c 'import json, sys; print(json.load(sys.stdin).get("collision_planes", ""))' < "$demo/assets/manifest.json")
    fi
    if [[ $planes == authored ]]; then
        fixture=fixtures.temple_perfect_slide
        export MR64_TREASURE_ENTITIES=1
    elif [[ $(head -c 8 "$assets/gameplay.bin") == MR64GP02 ]]; then
        fixture=fixtures.temple_perfect_landing
    fi
fi
# The simulator accepts a recording header at startup. All effective controls
# and the 16 ms timestep come from the feedback route.
python3 n64/tools/mr64rec.py local/retail-us/DATA/t1.rec "$out/retail.bin" >"$out/recording.json"
export MR64_SIM_BINARY="$out/sim" MR64_SIM_LEVEL="$assets/level.bin" MR64_SIM_RECORDING="$out/retail.bin"
bash scripts/n64/sim.sh "$out/retail.log" >"$out/sim-build.log"
MR64_ENTITY_NAMES="$entities" MR64_EVENT_TRACE=1 \
    python3 n64/tools/sim_feedback.py "$fixture" "$assets/temple.bin" \
    --assets "$assets" --recording "$out/retail.bin" --max-ticks "$max_ticks" --dt .016 --trace "$out/host.csv" \
    --entities "$out/entities.csv" >"$out/host.log" 2>&1
grep -q 'fixture finished' "$out/host.log"
make -C "$out" -f "$mr64_repo/n64/engine/Makefile" VPATH="$mr64_repo/n64/engine" \
    FS_ROOT="$out/fs" BUILD_DIR="$out/obj" -j8 "$target.z64" >"$out/build.log" 2>&1
python3 scripts/n64/run_ares.py "$out/$target.z64" "$out/ares" --audio SDL --timeout "${MR64_LIVE_FINISH_TIMEOUT:-3600}" >"$out/result.json"
python3 n64/tools/check_live_finish.py ${options[@]+"${options[@]}"} "$out/host.csv" "$out/ares/log.txt" >"$out/live-finish.json"
python3 n64/tools/check_audio_counters.py "$out/ares/log.txt" >"$out/audio.json"
cat "$out/live-finish.json"
