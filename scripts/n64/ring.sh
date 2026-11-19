#!/usr/bin/env bash
# Ordinary two hidden keys, timed maze and an actual consumed-key ROM restore.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
cd "$mr64_repo"
label="${1:?fresh run label}"
export MR64_COMPONENT_ROM=n5_ring MR64_MAX_TICKS=24000 MR64_INVENTORY_TRACE=1
export MR64_ENTITY_NAMES=FOYAMASK,WORKSMASK,EXITUP,EXITDOWN,WATWORKS,SKIN,SKINKEY,HDBAR,KEY1,KEY2,RING,HDKEY1,HDKEY2
export MR64_SNAPSHOT_TICKS="${MR64_SNAPSHOT_TICKS:-1450,10400,16000,18150,18825,19050}"
bash scripts/n64/swimming.sh "$label" fixtures.spikes_n64_ring MAZER
out="$mr64_repo/build/n64/level-runs/$label"
python3 n64/tools/check_ring.py "$out/assets" "$out/host.log" "$out/ares/log.txt" "$out/host-entities.csv" "$out/rom.csv" > "$out/ring.json"
