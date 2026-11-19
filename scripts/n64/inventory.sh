#!/usr/bin/env bash
# Actual normal-start T2 key collection, return, lock and snapshot component.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
cd "$mr64_repo"
label="${1:?fresh run label}"
export MR64_COMPONENT_ROM=n5_inventory MR64_INVENTORY_TRACE=1 MR64_MAX_TICKS=16000
export MR64_SNAPSHOT_TICKS="${MR64_SNAPSHOT_TICKS:-1450,7355,8100,8900,10000,10250}"
bash scripts/n64/swimming.sh "$label" fixtures.spikes_n64_return MZENTER
out="$mr64_repo/build/n64/level-runs/$label"
python3 n64/tools/check_inventory.py "$out/assets" "$out/host.log" "$out/ares/log.txt" "$out/host-entities.csv" > "$out/inventory.json"
echo "ok      inventory collection/lock/snapshot component: $out"
