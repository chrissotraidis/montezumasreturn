#!/usr/bin/env bash
# Replay a perfect stage recording on a standalone diagnostic cartridge.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
cd "$mr64_repo"
action=${1:?build or verify}
stage=${2:?cat, lair, monkey, circus, spikes, rat or halls}
shift 2
case "$stage" in
    cat) root=rec; target=n5_cat_av; room=ENDIT; treasure=88; score=80900 ;;
    lair) root=un; target=n5_perfect_stage; room=UNDONE; treasure=129; score=92700 ;;
    monkey) root=platter; target=n5_perfect_stage; room=GONER; treasure=113; score=72100 ;;
    circus) root=flingy; target=n5_perfect_stage; room=ENDIT; treasure=99; score=68000 ;;
    spikes) root=t2; target=n5_perfect_stage; room=T2DOWN; treasure=109; score=73500 ;;
    rat) root=christ; target=n5_perfect_stage; room=RATEND; treasure=84; score=58800 ;;
    halls) root=wood; target=n5_perfect_stage; room=WSTART; treasure=69; score=71000 ;;
    *) exit 2 ;;
esac
host=$(cd "${1:?perfect host route}" && pwd -P)
fs=$(cd "${2:?staged campaign filesystem}" && pwd -P)
out=${3:?fresh private output directory}
[[ $out = /* ]] || out="$PWD/$out"
case "$action" in
  build)
    mkdir "$out"
    mkdir -p "$out/fs/t1"
    cp -R "$fs/$root/." "$out/fs/t1/"
    cp -R "$fs/t1/player" "$fs/t1/menu" "$out/fs/t1/"
    cp "$host/input.bin" "$out/fs/t1/temple.bin"
    export MR64_PLAYER_OPENING=1 MR64_RDP_COMPAT=1 MR64_SCENE_LIGHTING=1 MR64_ROOM_LIGHTING=flat
    make -C "$out" -f "$mr64_repo/n64/engine/Makefile" VPATH="$mr64_repo/n64/engine" \
        -j6 BUILD_DIR="$out/obj" FS_ROOT="$out/fs" "$target.z64" >"$out/build.log" 2>&1
    ;;
  verify)
    [[ -s "$out/$target.z64" ]] || { echo "Build the diagnostic cartridge first" >&2; exit 1; }
    python3 scripts/n64/run_ares.py "$out/$target.z64" "$out/ares" --timeout 3600 >"$out/ares.json"
    python3 n64/tools/campaign_log.py "$out/ares/log.txt" "$out/rom.csv" "$out/rom-entities.csv"
    python3 n64/tools/compare_replay.py "$host/host.csv" "$out/rom.csv" --tolerance 0 >"$out/parity.json"
    python3 - "$out/rom.csv" "$room" "$treasure" "$score" <<'PY'
import csv, sys
from collections import deque
with open(sys.argv[1], newline="") as source:
    end, = deque(csv.DictReader(source), maxlen=1)
if (end["room"], end["treasure"], end["score"], end["state"]) != (*sys.argv[2:], "4"):
    raise SystemExit("Expected a perfect stage exit")
PY
    ;;
  *) exit 2 ;;
esac
