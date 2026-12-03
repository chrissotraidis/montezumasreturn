#!/usr/bin/env bash
# Replay the perfect Cat recording on a standalone diagnostic cartridge.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
cd "$mr64_repo"
action=${1:?build or verify}
shift
host=$(cd "${1:?perfect Cat host route}" && pwd -P)
fs=$(cd "${2:?staged campaign filesystem}" && pwd -P)
out=${3:?fresh private output directory}
[[ $out = /* ]] || out="$PWD/$out"
case "$action" in
  build)
    mkdir "$out"
    mkdir -p "$out/fs/t1"
    cp -R "$fs/rec/." "$out/fs/t1/"
    cp -R "$fs/t1/player" "$fs/t1/menu" "$out/fs/t1/"
    cp "$host/input.bin" "$out/fs/t1/temple.bin"
    export MR64_PLAYER_OPENING=1 MR64_RDP_COMPAT=1 MR64_SCENE_LIGHTING=1 MR64_ROOM_LIGHTING=flat
    make -C "$out" -f "$mr64_repo/n64/engine/Makefile" VPATH="$mr64_repo/n64/engine" \
        -j6 BUILD_DIR="$out/obj" FS_ROOT="$out/fs" n5_cat_av.z64 >"$out/build.log" 2>&1
    ;;
  verify)
    [[ -s "$out/n5_cat_av.z64" ]] || { echo "Build the Cat diagnostic cartridge first" >&2; exit 1; }
    python3 scripts/n64/run_ares.py "$out/n5_cat_av.z64" "$out/ares" --timeout 3600 >"$out/ares.json"
    python3 n64/tools/campaign_log.py "$out/ares/log.txt" "$out/rom.csv" "$out/rom-entities.csv"
    python3 n64/tools/compare_replay.py "$host/host.csv" "$out/rom.csv" --tolerance 0 >"$out/parity.json"
    python3 - "$out/rom.csv" <<'PY'
import csv, sys
from collections import deque
with open(sys.argv[1], newline="") as source:
    end, = deque(csv.DictReader(source), maxlen=1)
if (end["room"], end["treasure"], end["score"], end["state"]) != ("ENDIT", "88", "80900", "4"):
    raise SystemExit("Expected a perfect Cat Caves exit")
PY
    ;;
  *) exit 2 ;;
esac
