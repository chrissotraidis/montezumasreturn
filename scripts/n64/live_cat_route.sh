#!/usr/bin/env bash
# Regenerate a full normal Cat route with the playable controller clock.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
assets="$(cd "${1:?converted Cat stage directory}" && pwd -P)"
recording="$(cd "$(dirname -- "${2:?Cat retail reference recording}")" && pwd -P)/$(basename -- "$2")"
label="${3:?fresh label}"
[[ $label =~ ^[A-Za-z0-9][A-Za-z0-9._-]*$ ]] || exit 2
case "${4:-normal}" in
    normal) fixture=fixtures.cat_caves_n64_live ;;
    shaft-camera) fixture=fixtures.cat_caves_shaft_camera ;;
    pipe-pearls) fixture=fixtures.cat_caves_pipe_pearls; export MR64_TREASURE_ENTITIES=1 ;;
    key-shelf) fixture=fixtures.cat_caves_key_shelf; export MR64_TREASURE_ENTITIES=1 ;;
    turtle-rings) fixture=fixtures.cat_caves_turtle_pearls; export MR64_TREASURE_ENTITIES=1 ;;
    turtle-recovery) fixture=fixtures.cat_caves_turtle_recovery; export MR64_TREASURE_ENTITIES=1 ;;
    cart-pearls) fixture=fixtures.cat_caves_cart_pearls; export MR64_TREASURE_ENTITIES=1 ;;
    wind-pearls) fixture=fixtures.cat_caves_wind_pearls; export MR64_TREASURE_ENTITIES=1 ;;
    lower-cave) fixture=fixtures.cat_caves_lower_cave; export MR64_TREASURE_ENTITIES=1 ;;
    statue-room) fixture=fixtures.cat_caves_statue_room; export MR64_TREASURE_ENTITIES=1 ;;
    statue-wall) fixture=fixtures.cat_caves_statue_wall; export MR64_TREASURE_ENTITIES=1 ;;
    statue-bump) fixture=fixtures.cat_caves_statue_bump; export MR64_TREASURE_ENTITIES=1 ;;
    stal-coin) fixture=fixtures.cat_caves_stal_coin; export MR64_TREASURE_ENTITIES=1 ;;
    bunch-coins) fixture=fixtures.cat_caves_bunch_coins; export MR64_TREASURE_ENTITIES=1 ;;
    high-coins) fixture=fixtures.cat_caves_high_coins; export MR64_TREASURE_ENTITIES=1 ;;
    perfect) fixture=fixtures.cat_caves_perfect; export MR64_TREASURE_ENTITIES=1 ;;
    cart-jump) fixture=fixtures.cat_caves_cart_jump; export MR64_TREASURE_ENTITIES=1 ;;
    cart-log) fixture=fixtures.cat_caves_cart_log; export MR64_TREASURE_ENTITIES=1 ;;
    *) echo "unknown Cat Caves route: $4" >&2; exit 2 ;;
esac
cd "$mr64_repo"
out="$PWD/build/n64/campaign/$label"
mkdir -p "$(dirname "$out")"
mkdir "$out"
export MR64_START_FIRST=1 MR64_LEVEL_NAME=rec MR64_SIM_BINARY="$out/sim"
export MR64_SIM_LEVEL="$assets/level.bin" MR64_SIM_RECORDING="$recording"
if [[ -z ${SDKROOT:-} ]] && command -v xcrun >/dev/null; then export SDKROOT="$(xcrun --sdk macosx --show-sdk-path)"; fi
bash scripts/n64/sim.sh "$out/sim.log" feedback </dev/null >"$out/sim-build.log"
local/n64/venv/bin/python n64/tools/sim_feedback.py "$fixture" "$out/input.bin" \
    --assets "$assets" --recording "$recording" --trace "$out/host.csv" --dt .016 \
    --max-ticks 85000 --require-clear ENDIT >"$out/host.log" 2>&1
