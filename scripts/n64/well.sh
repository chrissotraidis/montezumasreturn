#!/usr/bin/env bash
# Normal-start T2 WELL key, shelf jump and return to dry DUH.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
cd "$mr64_repo"
label="${1:?fresh run label}"
export MR64_COMPONENT_ROM=n5_well MR64_INVENTORY_TRACE=1 MR64_MAX_TICKS=16000
export MR64_SNAPSHOT_TICKS="${MR64_SNAPSHOT_TICKS:-1450,7355,10000,10400,10800,10850}"
bash scripts/n64/swimming.sh "$label" fixtures.spikes_n64_well DUH
out="$mr64_repo/build/n64/level-runs/$label"
python3 n64/tools/check_well.py "$out/host.log" "$out/ares/log.txt" "$out/rom.csv" > "$out/well.json"
