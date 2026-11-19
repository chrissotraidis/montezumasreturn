#!/usr/bin/env bash
# Normal earned rope, real attached reset/load and exit through the bull door.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
cd "$mr64_repo"
label="${1:?fresh run label}"
export MR64_COMPONENT_ROM=n5_rope MR64_MAX_TICKS=31000 MR64_INVENTORY_TRACE=1 MR64_ROPE_TRACE=1
export MR64_ENTITY_NAMES=SKG_ENTER,WATWORKS,FOYAMASK,WORKSMASK,EXITUP,EXITDOWN,SKIN,SKINKEY,SKDEND,BULLRING,BULLMASK,KEY1,KEY2,RING,BULLDOOR,HDBAR,APPROACH,WATWHEEL,HAMSTER
export MR64_SWIM_TARGETS=SKINKEY,BULLRING,APPROACH,WATWHEEL,BULLMASK,BULLDOOR
export MR64_SNAPSHOT_TICKS="${MR64_SNAPSHOT_TICKS:-1450,10400,16000,18150,18825,26850}"
bash scripts/n64/swimming.sh "$label" fixtures.spikes_n64_bull_rope SLIDE
