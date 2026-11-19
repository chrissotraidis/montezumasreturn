#!/usr/bin/env bash
# Mixed model faces and ordinary BOOJUMP contacts, with a rotating-pad restore.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
cd "$mr64_repo"
label="${1:?fresh run label}"
export MR64_COMPONENT_ROM=n5_boojump MR64_PATH_TRACE_ROOM=BOOJUMP MR64_MAX_TICKS=16000
export MR64_SNAPSHOT_TICKS="${MR64_SNAPSHOT_TICKS:-1450,7355,10400,11800,12000,12100}"
bash scripts/n64/swimming.sh "$label" fixtures.spikes_n64_boojump HDKEE
out="$mr64_repo/build/n64/level-runs/$label"
python3 n64/tools/check_model_faces.py "$out/assets" "$out/host.log" "$out/ares/log.txt" "$out/rom.csv" > "$out/model-faces.json"
