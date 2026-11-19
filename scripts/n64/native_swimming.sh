#!/usr/bin/env bash
# Read-only native T2 swimming reference with the required telemetry profile.
# Usage: native_swimming.sh FRESH_LABEL [FIXTURE_STEM]
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
cd "$mr64_repo"
label="${1:?fresh native run label}"
fixture="${2:-spikes_n64_ball}"
out="$mr64_repo/build/n64/ref/$label"
[[ ! -e $out ]] || { echo "Choose a fresh run label: $out" >&2; exit 1; }
[[ -f scripts/fixtures/$fixture.py ]] || { echo "Missing fixture: $fixture" >&2; exit 1; }
# Guard feedback needs its ID; platform boarding needs anonymous BEACH bodies.
MONTE_ENTITY_PHYSICS_STATE=1 MONTE_ENTITY_ANONYMOUS_ROOM=BEACH \
    python3 scripts/verify_native_feedback.py "$out" \
    --route "scripts/fixtures/$fixture.py" --guest-args='-wt2.wpr t2' \
    --clock-step 8 --seconds 160 --frame-every 600 \
    --entity-ids PLAYER,SKG_ENTER,WATWORKS,FOYAMASK,WORKSMASK,EXITUP,EXITDOWN --close-on-stop
