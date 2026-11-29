#!/usr/bin/env bash
# Build and run the host physics simulator against the converted level and replay.
# Usage: scripts/n64/sim.sh [output-log]   (default build/n64/sim.log)
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
out="${1:-$mr64_repo/build/n64/sim.log}"
binary="${MR64_SIM_BINARY:-$mr64_repo/build/n64/sim}"
mkdir -p "$(dirname -- "$binary")"
if [[ -z ${SDKROOT:-} ]] && command -v xcrun >/dev/null; then
    export SDKROOT="$(xcrun --sdk macosx --show-sdk-path)"
fi
sim_flags=(-std=c2x -O2 -Wall -Werror -ffp-contract=off)
if [[ ${MR64_PLAYER_OPENING:-0} == 1 ]]; then
    sim_flags+=(-DMR64_PLAYER_OPENING)
fi
clang "${sim_flags[@]}" -I"$mr64_repo/n64/engine" -o "$binary" \
    "$mr64_repo/n64/host/sim.c" "$mr64_repo/n64/engine/player.c" "$mr64_repo/n64/engine/world.c" \
    "$mr64_repo/n64/engine/autopilot.c" "$mr64_repo/n64/engine/bodies.c" "$mr64_repo/n64/engine/events.c" \
    "$mr64_repo/n64/engine/particles.c" "$mr64_repo/n64/engine/scene_lights.c" "$mr64_repo/n64/engine/scene_light_frames.c" "$mr64_repo/n64/engine/lights.c" "$mr64_repo/n64/engine/factories.c" "$mr64_repo/n64/engine/poses.c" "$mr64_repo/n64/engine/actors.c" "$mr64_repo/n64/engine/combat.c" "$mr64_repo/n64/engine/campaign.c" \
    "$mr64_repo/n64/engine/animation.c" "$mr64_repo/n64/engine/session.c" "$mr64_repo/n64/engine/snapshot.c"
"$binary" "${MR64_SIM_LEVEL:-$mr64_repo/build/n64/fs/t1/level.bin}" "${MR64_SIM_RECORDING:-$mr64_repo/build/n64/fs/t1/t1rec.bin}" "${@:2}" >"$out"
echo "$out"
