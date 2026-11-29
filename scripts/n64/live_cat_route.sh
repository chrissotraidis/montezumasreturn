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
    pipe-pearls) fixture=fixtures.cat_caves_pipe_pearls; export MR64_TREASURE_ENTITIES=1 ;;
    key-shelf) fixture=fixtures.cat_caves_key_shelf; export MR64_TREASURE_ENTITIES=1 ;;
    turtle-rings) fixture=fixtures.cat_caves_turtle_pearls; export MR64_TREASURE_ENTITIES=1 ;;
    turtle-recovery) fixture=fixtures.cat_caves_turtle_recovery; export MR64_TREASURE_ENTITIES=1 ;;
    cart-pearls) fixture=fixtures.cat_caves_cart_pearls; export MR64_TREASURE_ENTITIES=1 ;;
    wind-pearls) fixture=fixtures.cat_caves_wind_pearls; export MR64_TREASURE_ENTITIES=1 ;;
    *) echo "expected normal, pipe-pearls, key-shelf, turtle-rings, turtle-recovery, cart-pearls or wind-pearls" >&2; exit 2 ;;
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
    --max-ticks 85000 >"$out/host.log" 2>&1
# The feedback runner also writes partial traces when a fixture stops early.
grep -q '^fixture finished .*last room ENDIT ' "$out/host.log"
