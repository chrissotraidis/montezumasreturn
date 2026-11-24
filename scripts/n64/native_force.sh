#!/usr/bin/env bash
# Original FUNNEL evaluator and scalar boundary cases, then production C fit.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
cd "$mr64_repo"
out="$mr64_repo/build/n64/ref/${1:?fresh native run label}"
[[ ! -e $out ]] || { echo "Choose a fresh run label: $out" >&2; exit 1; }
MONTE_AXIS_SCALE_ORACLE="$out/axis-scale-oracle.csv" \
MONTE_AXIS_RADIAL_TRACE="$out/axis-radial.csv" \
MONTE_PLAYER_FORCE_INPUT_TRACE=1 \
MONTE_PLAYER_PHYS_VECTOR_TRACE="$out/player-vectors.csv" \
MONTE_PLAYER_PHYS_FIRST_TICK=9400 MONTE_PLAYER_PHYS_LAST_TICK=9800 \
MONTE_ENTITY_WORLD_FRAME=1 MONTE_ENTITY_MATRIX=1 MONTE_ENTITY_ORIENTATION=1 MONTE_ENTITY_PHYSICS_STATE=1 \
MONTE_ENTITY_ANONYMOUS_ROOM=BEACH,ENDOR,MCEAST,HOEAST,WELL,SKALLEY,SKALLEY2,FUNNEL,HDKEE,MZENTER,MZRIGHT,MZT,MZEXIT,MAZER,MCWEST,HOWEST,CONVOY,ESCAPE \
    python3 scripts/verify_native_feedback.py "$out" \
    --route scripts/fixtures/spikes_native_force.py --guest-args='-wt2.wpr t2' \
    --clock-step 8 --seconds 180 --frame-every 1000000 \
    --entity-ids PLAYER,SKG_ENTER,SKG_GUARD,WATWORKS,FOYAMASK,WORKSMASK,EXITUP,EXITDOWN,SKIN,SKINKEY,SKDEND,HDBAR,KEY1,KEY2,RING,WATWHEEL,BULLDOOR,BULLMASK,BULLRING,HAMSTER,APPROACH,SKB0,SKB1,SKB2 \
    --close-on-stop
clang -std=c11 -O2 -Wall -Wextra -Werror -ffp-contract=off -I n64/engine \
    n64/host/force_field_probe.c -lm -o "$out/force-field-probe"
python3 n64/tools/check_axis_radial.py "$out" "$out/force-field-probe" > "$out/native-c-fit.json"
echo "ok      native axis-radial observations and production C fit: $out"
