#!/usr/bin/env bash
# Normal-start T2 return bumpers, including an airborne post-impact ROM restore.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
cd "$mr64_repo"
label="${1:?fresh run label}"
export MR64_COMPONENT_EXPECTED_SCORE=10500
export MR64_COMPONENT_ROM=n5_funnel MR64_MAX_TICKS=19000 MR64_INVENTORY_TRACE=1 MR64_BUMPER_TRACE=1
export MR64_ENTITY_NAMES=FOYAMASK,WORKSMASK,EXITUP,EXITDOWN,WATWORKS,SKIN,SKINKEY,HDBAR
export MR64_SNAPSHOT_TICKS="${MR64_SNAPSHOT_TICKS:-1450,7355,10400,15400,16750,16800}"
bash scripts/n64/swimming.sh "$label" fixtures.spikes_n64_funnel MCEAST
out="$mr64_repo/build/n64/level-runs/$label"
python3 n64/tools/check_wrapped_bumpers.py "$out/assets" "$out/host.log" "$out/ares/log.txt" "$out/rom.csv" --expected-score "$MR64_COMPONENT_EXPECTED_SCORE" > "$out/wrapped-bumpers.json"
