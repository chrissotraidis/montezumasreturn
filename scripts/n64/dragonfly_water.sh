#!/usr/bin/env bash
# Build and test a private Dragonfly cartridge at the selected scope.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
cd "$mr64_repo"
mode=${1:?supply drain, normal, discs, bridge, boss, host-west, host-arena, host-finish, host-pearls, host-arc, host-dome, host-perfect or host-swarm}
out=${2:?supply a fresh private build directory}
if [[ $mode == host-pearls || $mode == host-arc || $mode == host-dome || $mode == host-perfect ]]; then
    clock=(--dt .016)
else
    clock=(--dt-from "${3:?supply the matching private native campaign.csv}")
fi
level=WATER
stage=water
probe=n5_dragonfly_water
export MR64_DRAGONFLY_DRAIN_PROBE=0
case "$mode" in
    host-pearls|host-arc|host-dome|host-perfect)
        fixture=fixtures.dragonfly_write_pearls
        if [[ $mode == host-arc ]]; then fixture=fixtures.dragonfly_opening_arc; fi
        if [[ $mode == host-dome ]]; then fixture=fixtures.dragonfly_dome_pearls; fi
        if [[ $mode == host-perfect ]]; then fixture=fixtures.dragonfly_perfect; fi
        export MR64_TREASURE_ENTITIES=1
        ;;
    host-swarm)
        level=WATERX
        stage=waterx
        fixture=fixtures.dragonfly_n64_swarm
        ;;
    host-finish)
        fixture=fixtures.dragonfly_n64_finish
        export MR64_INVENTORY_TRACE=1
        ;;
    host-west|host-arena)
        if [[ $mode == host-west ]]; then
            fixture=fixtures.dragonfly_n64_west_return
        else
            fixture=fixtures.dragonfly_n64_boss_entry
        fi
        export MR64_INVENTORY_TRACE=1
        ;;
    drain)
        export MR64_DRAGONFLY_DRAIN_PROBE=1
        fixture=fixtures.dragonfly_n64_drain
        probe=n5_level_prefix_av
        cartridge=drain-probe
        ;;
    normal)
        fixture=fixtures.dragonfly_n64_write_entry
        export MR64_PARTICLE_TRACE=1
        cartridge=Dragonfly-Dungeon
        ;;
    discs|bridge)
        fixture=fixtures.dragonfly_n64_two_discs
        if [[ $mode == bridge ]]; then fixture=fixtures.dragonfly_n64_write_return; fi
        export MR64_PARTICLE_TRACE=1 MR64_ENTITY_NAMES=FBZOO,FZONE
        cartridge=Dragonfly-Dungeon
        ;;
    boss)
        level=WATERX
        stage=waterx
        fixture=fixtures.dragonfly_n64_boss_light
        export MR64_ENTITY_NAMES=BIGMIKE,MMIKE0,MMIKE1,BMLIGHT
        cartridge=Dragonfly-Dungeon-Boss
        ;;
    *) echo "Choose drain, normal, discs, bridge, boss, host-west, host-arena, host-finish, host-pearls, host-arc, host-dome, host-perfect or host-swarm" >&2; exit 2 ;;
esac
[[ $out = /* ]] || out="$mr64_repo/$out"
mkdir "$out"
export MR64_INCLUDE_TEST_RECORDINGS=0 MR64_SCENE_LIGHTING=1 MR64_ROOM_LIGHTING=flat
export MR64_FS_ROOT="$out/fs" MR64_ASSET_OUT="$out/assets"
bash scripts/n64/assets.sh water "$level.LEV" >"$out/convert.log"
if [[ $mode != host-* ]]; then
    mv "$out/fs/water" "$out/fs/t1"
    make -C "$out" -f "$mr64_repo/n64/engine/Makefile" VPATH="$mr64_repo/n64/engine" -j8 BUILD_DIR="$out/live-obj" FS_ROOT="$out/fs" n5_level_play.z64 >"$out/live-build.log"
    mv "$out/n5_level_play.z64" "$out/$cartridge.z64"
    python3 scripts/n64/rom_order.py "$out/$cartridge.z64" "$out/$cartridge.n64"
fi
python3 - "$out/neutral.bin" <<'PY'
from pathlib import Path
import struct, sys
Path(sys.argv[1]).write_bytes(b"MR64RP01"+struct.pack(">IfH",1,.016,0))
PY
if [[ $mode == host-perfect && $(head -c 8 "$out/assets/gameplay.bin") == MR64GP02 ]]; then
    fixture=fixtures.dragonfly_perfect_landings
fi
export MR64_START_FIRST=1 MR64_LEVEL_NAME="$stage"
export MR64_SIM_BINARY="$out/sim" MR64_SIM_LEVEL="$out/assets/level.bin" MR64_SIM_RECORDING="$out/neutral.bin"
bash scripts/n64/sim.sh "$out/sim.log" >"$out/sim-build.log"
python3 n64/tools/sim_feedback.py "$fixture" "$out/input.bin" \
    --assets "$out/assets" --recording "$out/neutral.bin" --max-ticks 85000 --trace "$out/host.csv" "${clock[@]}" >"$out/host.log" 2>&1
if [[ $mode == host-* ]]; then
    python3 n64/tools/check_dragonfly_inventory.py "${mode#host-}" "$out/host.csv" "$out/host.log" >"$out/outcome.json"
    exit 0
fi
cp "$out/input.bin" "$out/fs/t1/temple.bin"
make -C "$out" -f "$mr64_repo/n64/engine/Makefile" VPATH="$mr64_repo/n64/engine" -j8 BUILD_DIR="$out/replay-obj" FS_ROOT="$out/fs" "$probe.z64" >"$out/replay-build.log"
mv "$out/$probe.z64" "$out/route.z64"
python3 scripts/n64/run_ares.py "$out/route.z64" "$out/ares" --timeout 600 --audio SDL >"$out/ares.json"
python3 n64/tools/campaign_log.py "$out/ares/log.txt" "$out/rom.csv" "$out/rom-entities.csv"
python3 n64/tools/compare_replay.py "$out/host.csv" "$out/rom.csv" >"$out/parity.json"
python3 n64/tools/check_audio_counters.py "$out/ares/log.txt" >"$out/audio.json"
python3 n64/tools/check_residency.py "$out/assets" "$out/ares/log.txt" >"$out/residency.json"
python3 n64/tools/av_log.py "$out/ares/log.txt" "$out/captures" >"$out/av.json"
python3 n64/tools/check_profile.py "$out/ares/log.txt" --dragonfly-drain-prefix --completion 'ok direct level input prefix' >"$out/profile.json"
if [[ "$mode" == drain ]]; then
    python3 n64/tools/check_dragonfly_drain.py "$reference" "$out/host.csv" "$out/rom.csv" >"$out/outcome.json"
else
    python3 n64/tools/check_dragonfly_water.py "$mode" "$out/assets" "$reference" \
        "$out/host.log" "$out/ares/log.txt" "$out/rom.csv" >"$out/outcome.json"
fi
