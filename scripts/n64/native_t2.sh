#!/usr/bin/env bash
# Original full normal T2; explicitly observe its authored terminal exit.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
cd "$mr64_repo"
out="$mr64_repo/build/n64/ref/${1:?fresh native run label}"
[[ ! -e $out ]] || { echo "Choose a fresh run label: $out" >&2; exit 1; }
MONTE_ENTITY_WORLD_FRAME=1 MONTE_ENTITY_MATRIX=1 MONTE_ENTITY_ORIENTATION=1 MONTE_ENTITY_PHYSICS_STATE=1 \
MONTE_ENTITY_ANONYMOUS_ROOM=BEACH,ENDOR,MCEAST,HOEAST,WELL,SKALLEY,SKALLEY2,FUNNEL,HDKEE,MZENTER,MZRIGHT,MZT,MZEXIT,MAZER,MCWEST,HOWEST,CONVOY,ESCAPE \
    python3 scripts/verify_native_feedback.py "$out" \
    --route scripts/fixtures/spikes_native_complete.py --guest-args='-wt2.wpr t2' \
    --clock-step 8 --seconds 180 --frame-every 600 \
    --entity-ids PLAYER,SKG_ENTER,SKG_GUARD,WATWORKS,FOYAMASK,WORKSMASK,EXITUP,EXITDOWN,SKIN,SKINKEY,SKDEND,HDBAR,KEY1,KEY2,RING,WATWHEEL,BULLDOOR,BULLMASK,BULLRING,HAMSTER,APPROACH,SKB0,SKB1,SKB2 \
    --close-on-stop --accept-level-exit t2
