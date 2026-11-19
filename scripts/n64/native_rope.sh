#!/usr/bin/env bash
# Original controller route plus bounded read-only physics/parent telemetry.
# Usage: native_rope.sh FRESH_LABEL [door|coast|release]
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
cd "$mr64_repo"
label="${1:?fresh native run label}"
mode="${2:-door}"
case "$mode" in door|coast|release) ;; *) echo "Expected door/coast/release" >&2; exit 1 ;; esac
out="$mr64_repo/build/n64/ref/$label"
[[ ! -e $out ]] || { echo "Choose a fresh run label: $out" >&2; exit 1; }
MONTE_NATIVE_ROPE_MODE="$mode" \
MONTE_PLAYER_PHYS_VECTOR_TRACE="$out/player-vectors.csv" \
MONTE_PLAYER_PHYS_FIRST_TICK="${MONTE_PLAYER_PHYS_FIRST_TICK:-27915}" \
MONTE_PLAYER_PHYS_LAST_TICK="${MONTE_PLAYER_PHYS_LAST_TICK:-28800}" \
MONTE_ENTITY_BODY_STATE=1 MONTE_ENTITY_WORLD_FRAME=1 MONTE_ENTITY_MATRIX=1 \
MONTE_ENTITY_ORIENTATION=1 MONTE_ENTITY_PHYSICS_STATE=1 \
MONTE_ENTITY_ANONYMOUS_ROOM=BEACH,ENDOR,MCEAST,HOEAST,WELL,SKALLEY,SKALLEY2,FUNNEL,HDKEE,MZENTER,MZRIGHT,MZT,MZEXIT,MAZER,MCWEST,HOWEST \
    python3 scripts/verify_native_feedback.py "$out" \
    --route scripts/fixtures/spikes_native_bull_rope.py --guest-args='-wt2.wpr t2' \
    --clock-step 8 --seconds 180 --frame-every 600 \
    --entity-ids PLAYER,SKG_ENTER,SKG_GUARD,WATWORKS,FOYAMASK,WORKSMASK,EXITUP,EXITDOWN,SKIN,SKINKEY,SKDEND,HDBAR,KEY1,KEY2,RING,WATWHEEL,BULLDOOR,BULLMASK,BULLRING,HAMSTER,APPROACH \
    --close-on-stop
