#!/usr/bin/env bash
# Build a live bonus cartridge and replay ordinary controls to a specified outcome.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
cd "$mr64_repo"
level=${1:?supply bonus1 to bonus9}
[[ $level =~ ^bonus[1-9]$ ]] || exit 2
out=${2:?supply a fresh private build directory}
[[ $out = /* ]] || out="$mr64_repo/$out"
mkdir "$out"
export MR64_INCLUDE_TEST_RECORDINGS=0 MR64_SCENE_LIGHTING=1
export MR64_FS_ROOT="$out/fs" MR64_ASSET_OUT="$out/assets"
archive=$level
if [[ $level == bonus5 ]]; then archive=Bonus5; fi
record=$(echo "$level" | tr '[:lower:]' '[:upper:]')
MR64_STANDALONE_PLAYER_ASSETS=1 bash scripts/n64/assets.sh "$archive" "$record.LEV" >"$out/convert.log"
mkdir "$out/live-fs"
cp -R "$out/fs/$archive" "$out/live-fs/t1"
make -C n64/engine -j8 BUILD_DIR="$out/live-obj" FS_ROOT="$out/live-fs" n5_level_play.z64 >"$out/live-build.log"
mv n64/engine/n5_level_play.z64 "$out/$level.z64"
python3 scripts/n64/rom_order.py "$out/$level.z64" "$out/$level.n64"
python3 - "$out/neutral.bin" <<'PY'
from pathlib import Path
import struct, sys
Path(sys.argv[1]).write_bytes(b"MR64RP01"+struct.pack(">IfH",1,.016,0))
PY
dt=(--dt .016)
if [[ -n ${3:-} ]]; then dt=(--dt-from "$3"); fi
export MR64_START_FIRST=1 MR64_LEVEL_NAME="$level"
entities=()
fixture=fixtures.n64_bonus_timeout
outcome=${4:-timeout}
check_args=()
if [[ $outcome == perfect && $level == bonus1 ]]; then
    fixture=fixtures.bonus_collect
    export MR64_TREASURE_ENTITIES=1
elif [[ $outcome == perfect && $level == bonus2 ]]; then
    entities=(--entities "$out/host-entities.csv")
    fixture=fixtures.bonus2_whirl
    export MR64_TREASURE_ENTITIES=1
elif [[ $outcome == perfect && $level == bonus3 ]]; then
    entities=(--entities "$out/host-entities.csv")
    fixture=fixtures.bonus3_trap
    export MR64_TREASURE_ENTITIES=1
    check_args=(--collection 58 58 33500)
elif [[ $outcome == perfect && $level == bonus4 ]]; then
    fixture=fixtures.bonus4_angles
    export MR64_TREASURE_ENTITIES=1
    check_args=(--collection 107 107 60000)
elif [[ $outcome == perfect && $level == bonus5 ]]; then
    fixture=fixtures.bonus5_blocks
    export MR64_BONUS5_REFERENCE="${3:?supply the native bonus5 recording campaign.csv}"
elif [[ $outcome == perfect && $level == bonus6 ]]; then
    fixture=fixtures.bonus6_rings
    export MR64_TREASURE_ENTITIES=1
    check_args=(--collection 58 58 37000)
elif [[ $outcome == perfect && $level == bonus7 ]]; then
    fixture=fixtures.bonus7_flippers
    export MR64_TREASURE_ENTITIES=1
    check_args=(--collection 32 32 22000)
elif [[ $outcome == perfect && $level == bonus8 ]]; then
    fixture=fixtures.bonus8_perfect
    export MR64_TREASURE_ENTITIES=1
    entities=(--entities "$out/host-entities.csv")
    check_args=(--collection 48 48 30000)
elif [[ $outcome == perfect && $level == bonus9 ]]; then
    fixture=fixtures.bonus9_perfect
    if [[ ${MR64_PLAYER_OPENING:-0} == 1 ]]; then fixture=fixtures.bonus9_opening_perfect; fi
    export MR64_TREASURE_ENTITIES=1
    check_args=(--collection 30 30 30000)
elif [[ ( $outcome == drums || $outcome == rim || $outcome == perimeter ) && $level == bonus8 ]]; then
    roller_route=$outcome
    fixture=fixtures.bonus8_drum_crossing
    export MR64_TREASURE_ENTITIES=1
    entities=(--entities "$out/host-entities.csv")
    outcome=timeout
    check_args=(--collection 31 48 15500)
    if [[ $roller_route == perimeter ]]; then
        fixture=fixtures.bonus8_both_rims
        check_args=(--collection 30 48 21000)
    elif [[ $roller_route == rim ]]; then
        fixture=fixtures.bonus8_outer_gems
        check_args=(--collection 33 48 19000)
    fi
elif [[ $outcome == pearls && $level == bonus8 ]]; then
    fixture=fixtures.bonus8_rollers
    export MR64_TREASURE_ENTITIES=1
    outcome=death
    check_args=(--collection 11 48 5500)
elif [[ $outcome == gems && $level == bonus9 ]]; then
    fixture=fixtures.bonus9_gems
    export MR64_TREASURE_ENTITIES=1
    outcome=timeout
    check_args=(--collection 12 30 12000)
elif [[ $outcome != timeout && $outcome != death ]]; then
    echo "Supported outcomes are timeout, death, perfect for bonus1, bonus2, bonus3, bonus4, bonus5, bonus6, bonus7, bonus8 or bonus9, perimeter, rim, drums or pearls for bonus8, and gems for bonus9" >&2
    exit 2
fi
export MR64_SIM_BINARY="$out/sim" MR64_SIM_LEVEL="$out/assets/level.bin" MR64_SIM_RECORDING="$out/neutral.bin"
bash scripts/n64/sim.sh "$out/sim.log" >"$out/sim-build.log"
python3 n64/tools/sim_feedback.py "$fixture" "$out/input.bin" \
    --assets "$out/assets" --recording "$out/neutral.bin" --trace "$out/host.csv" ${entities[@]+"${entities[@]}"} "${dt[@]}" >"$out/host.log" 2>&1
mkdir "$out/replay-fs"
cp -R "$out/fs/$archive" "$out/replay-fs/t1"
cp "$out/input.bin" "$out/replay-fs/t1/temple.bin"
make -C n64/engine -j8 BUILD_DIR="$out/replay-obj" FS_ROOT="$out/replay-fs" n5_bonus_finish.z64 >"$out/replay-build.log"
mv n64/engine/n5_bonus_finish.z64 "$out/clock.z64"
python3 scripts/n64/run_ares.py "$out/clock.z64" "$out/ares" --timeout 300 >"$out/ares.json"
python3 n64/tools/campaign_log.py "$out/ares/log.txt" "$out/rom.csv" "$out/rom-entities.csv"
python3 n64/tools/compare_replay.py "$out/host.csv" "$out/rom.csv" >"$out/parity.json"
python3 n64/tools/check_audio_counters.py "$out/ares/log.txt" >"$out/audio.json"
python3 n64/tools/check_bonus_result.py "$out/ares/log.txt" "$out/rom.csv" "$outcome" ${check_args[@]+"${check_args[@]}"} >"$out/outcome.json"
if [[ $outcome == perfect ]]; then
    python3 n64/tools/bonus_route_pacing.py "$out/ares/log.txt" "$out/rom.csv" >"$out/pacing.json"
fi
