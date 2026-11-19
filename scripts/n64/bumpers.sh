#!/usr/bin/env bash
# Normal-start T2 BOPPER gameplay, sound and in-ROM snapshot component.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
cd "$mr64_repo"
label="${1:?fresh run label}"
export MR64_COMPONENT_ROM=n5_bumpers MR64_BUMPER_TRACE=1
export MR64_SNAPSHOT_TICKS="${MR64_SNAPSHOT_TICKS:-1450,3500,5200,5700,5900,6100}"
bash scripts/n64/swimming.sh "$label" fixtures.spikes_n64_boppers LILINK
out="$mr64_repo/build/n64/level-runs/$label"
python3 n64/tools/check_bumpers.py "$out/assets" "$out/host.log" "$out/ares/log.txt" > "$out/bumpers.json"
echo "ok      bumper gameplay/sound/snapshot component: $out"
