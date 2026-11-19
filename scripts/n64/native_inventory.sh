#!/usr/bin/env bash
# Native T2 key/return reference with anonymous pickup, hammer and platform data.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
cd "$mr64_repo"
label="${1:?fresh native run label}"
MONTE_ENTITY_PHYSICS_STATE=1 MONTE_ENTITY_ANONYMOUS_ROOM=BEACH,ENDOR,MCEAST \
    python3 scripts/verify_native_feedback.py "build/n64/ref/$label" \
    --route scripts/fixtures/spikes_n64_return.py --guest-args='-wt2.wpr t2' \
    --clock-step 8 --seconds 320 --frame-every 1200 \
    --entity-ids PLAYER,SKG_ENTER,WATWORKS,FOYAMASK,WORKSMASK,EXITUP,EXITDOWN,SKIN,SKINKEY --close-on-stop
