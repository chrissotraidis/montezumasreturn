#!/usr/bin/env bash
# Ordinary T2 entry through the HDKEE guard, hidden key and raised-bar return.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
cd "$mr64_repo"
label="${1:?fresh run label}"
export MR64_COMPONENT_ROM=n5_guard MR64_MAX_TICKS=19000 MR64_INVENTORY_TRACE=1
export MR64_ENTITY_NAMES=FOYAMASK,WORKSMASK,EXITUP,EXITDOWN,WATWORKS,SKIN,SKINKEY,HDBAR
export MR64_SNAPSHOT_TICKS="${MR64_SNAPSHOT_TICKS:-1450,7355,10400,15400,16000,16200}"
bash scripts/n64/swimming.sh "$label" fixtures.spikes_n64_guard FUNNEL
out="$mr64_repo/build/n64/level-runs/$label"
python3 n64/tools/check_guard.py "$out/host-entities.csv" "$out/ares/log.txt" "$out/rom.csv" "$out/host.log" > "$out/guard.json"
