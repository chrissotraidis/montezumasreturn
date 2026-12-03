#!/usr/bin/env bash
# Run a host route for any normal stage with the playable 16 ms clock and
# list the treasure it leaves behind.
#
# usage: bash scripts/n64/live_stage_route.sh CONVERTED_LEVEL_DIR LEVEL FIXTURE LABEL [END_ROOM]
#   CONVERTED_LEVEL_DIR  e.g. build/n64/campaign-assets/LABEL/converted/christ
#   LEVEL                level record name (christ, wood, un, ...); the retail
#                        (sets MR64_LEVEL_NAME)
#   FIXTURE              module under scripts/fixtures, e.g. rat_n64_complete
#   END_ROOM             optional room that must be cleared (campaign state 4)
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
assets="$(cd "${1:?converted level directory}" && pwd -P)"
level="${2:?level name}"; fixture="${3:?fixture module}"; label="${4:?fresh label}"; end_room="${5:-}"
[[ $label =~ ^[A-Za-z0-9][A-Za-z0-9._-]*$ ]] || exit 2
# The original Halls fixture also drives native-timestep replay checks.
# Its live variant times the Rooter jump for this wrapper's fixed 16 ms clock.
if [[ $fixture == halls_n64_complete ]]; then fixture=halls_live_finish; fi
cd "$mr64_repo"
out="$PWD/build/n64/campaign/$label"
mkdir -p "$(dirname "$out")"; mkdir "$out"
# The recording is only a header; feedback supplies the inputs. Levels without
# a retail .rec use Temple's.
rec="local/retail-us/DATA/$level.rec"; [[ -f $rec ]] || rec="local/retail-us/DATA/t1.rec"
python3 n64/tools/mr64rec.py "$rec" "$out/retail.bin" >"$out/recording.json"
export MR64_START_FIRST=1 MR64_LEVEL_NAME="$level" MR64_SIM_BINARY="$out/sim" MR64_TREASURE_ENTITIES=1
export MR64_SIM_LEVEL="$assets/level.bin" MR64_SIM_RECORDING="$out/retail.bin"
if [[ -z ${SDKROOT:-} ]] && command -v xcrun >/dev/null; then export SDKROOT="$(xcrun --sdk macosx --show-sdk-path)"; fi
bash scripts/n64/sim.sh "$out/sim.log" feedback </dev/null >"$out/sim-build.log"
args=("fixtures.$fixture" "$out/input.bin" --assets "$assets" --recording "$out/retail.bin"
      --trace "$out/host.csv" --dt .016 --max-ticks 150000)
[[ -z $end_room ]] || args+=(--require-clear "$end_room")
local/n64/venv/bin/python n64/tools/sim_feedback.py "${args[@]}" >"$out/host.log" 2>&1 || status=$?
grep -E '^(fixture|remaining treasure)' "$out/host.log" || true
tail -1 "$out/host.csv" | cut -d, -f8,14,15,16,24
exit "${status:-0}"

