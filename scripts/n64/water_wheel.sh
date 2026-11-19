#!/usr/bin/env bash
# Ordinary normal start, earned WATKEY, depleted-air restore and wheel opening.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
cd "$mr64_repo"
label="${1:?fresh run label}"
export MR64_COMPONENT_ROM=n5_waterwheel MR64_MAX_TICKS=32000 MR64_INVENTORY_TRACE=1
export MR64_ENTITY_NAMES=SKG_ENTER,WATWORKS,FOYAMASK,WORKSMASK,EXITUP,EXITDOWN,SKIN,SKINKEY,SKDEND,BULLRING,BULLMASK,KEY1,KEY2,RING,BULLDOOR,HDBAR,APPROACH,WATWHEEL,HAMSTER
export MR64_SWIM_TARGETS=FOYAMASK,WORKSMASK,EXITUP,EXITDOWN,WATWORKS,WATWHEEL
export MR64_SNAPSHOT_TICKS="${MR64_SNAPSHOT_TICKS:-1450,10400,16000,18150,18825,25000}"
bash scripts/n64/swimming.sh "$label" fixtures.spikes_n64_water_wheel TANK
out="$mr64_repo/build/n64/level-runs/$label"
python3 n64/tools/check_water_wheel.py "$out/host.log" "$out/ares/log.txt" "$out/host-entities.csv" "$out/rom.csv" > "$out/water-wheel.json"
