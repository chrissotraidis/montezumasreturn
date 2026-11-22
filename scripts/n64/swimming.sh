#!/usr/bin/env bash
# Normal T2 entry, isolated host/ROM swimming component evidence.
# Usage: swimming.sh LABEL [FIXTURE [WORKS|BEACH|BALL|LILINK]]
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
cd "$mr64_repo"
label="${1:?fresh run label}"
fixture="${2:-fixtures.spikes_opening}"
destination="${3:-WORKS}"
component="${MR64_COMPONENT_ROM:-n5_swim}"
case "$component" in
    n5_swim) rom_name=swimming ;;
    n5_waterwheel) rom_name=water-wheel ;;
    n5_appearance) rom_name=appearance ;;
    n5_rope) rom_name=bull-rope ;;
    n5_conveyor) rom_name=conveyor ;;
    n5_t2) rom_name=t2 ;;
    n5_bumpers) rom_name=bumpers ;;
    n5_inventory) rom_name=inventory ;;
    n5_well) rom_name=well ;;
    n5_boojump) rom_name=boojump ;;
    n5_guard) rom_name=guard ;;
    n5_funnel) rom_name=funnel ;;
    n5_ring) rom_name=ring ;;
    *) echo "Unsupported component ROM: $component" >&2; exit 1 ;;
esac
out="$mr64_repo/build/n64/level-runs/$label"
[[ ! -e $out ]] || { echo "Choose a fresh run label: $out" >&2; exit 1; }
mkdir -p "$out/fs/t1"
git rev-parse HEAD > "$out/commit.txt"
git diff --stat > "$out/worktree.txt"
bash scripts/n64/doctor.sh > "$out/doctor.log"
python3 n64/tools/mr64conv.py --level T2.LEV local/retail-us/DATA/t2.wpr "$out/assets" > "$out/assets.log"
bash scripts/n64/sim.sh "$out/sim-build.log" > "$out/sim-build-path.txt"
MR64_START_FIRST=1 MR64_LEVEL_NAME=t2 MR64_SWIM_TRACE=1 MR64_SWIM_ORIENTATION_TRACE=1 \
MR64_SNAPSHOT_TICKS="${MR64_SNAPSHOT_TICKS:-1200,1350,1450,1700,2050,2350}" \
MR64_ENTITY_NAMES="${MR64_ENTITY_NAMES:-FOYAMASK,WORKSMASK,EXITUP,EXITDOWN,WATWORKS,SKIN,SKINKEY}" \
    python3 n64/tools/sim_feedback.py "$fixture" "$out/temple.bin" \
    --assets "$out/assets" --recording build/n64/fs/t1/t1rec.bin \
    --trace "$out/host.csv" --entities "$out/host-entities.csv" \
    --dt-from build/native/spikes-earned-01/campaign.csv --max-ticks "${MR64_MAX_TICKS:-8000}" > "$out/host.log" 2>&1
grep -q '^fixture finished ' "$out/host.log"
host_check="$out/host.log"
if [[ $component == n5_t2 ]]; then
    # Choose an observed mixed skull state if fixed checkpoints missed it.
    host_check="$(MR64_START_FIRST=1 MR64_LEVEL_NAME=t2 MR64_SWIM_TRACE=1 MR64_SWIM_ORIENTATION_TRACE=1 \
        python3 n64/tools/t2_host_restore.py "$out" "$fixture" \
        --recording build/n64/fs/t1/t1rec.bin --dt-from build/native/spikes-earned-01/campaign.csv)"
fi
printf '%s\n' "$host_check" > "$out/host-check.txt"

cp "$out/assets/"*.bin "$out/fs/t1/"
cp "$out/temple.bin" "$out/fs/t1/temple.bin"
cp -R "$out/assets/music" "$out/assets/effects" "$out/fs/t1/"
python3 - "$out/fs/t1/swim-targets.bin" <<'PY'
import os,struct,sys
from pathlib import Path
sys.path.insert(0,'n64/tools')
from mr64events import fnv
names=os.environ.get('MR64_SWIM_TARGETS','FOYAMASK,WORKSMASK,EXITUP,EXITDOWN,WATWORKS').split(',')
if not 1<=len(names)<=16 or len(set(names))!=len(names) or any(not n for n in names):
    raise ValueError('expected one to sixteen unique swimming target names')
Path(sys.argv[1]).write_bytes(b''.join(struct.pack('>I',fnv(n)) for n in names))
PY
mkdir -p "$out/fs/t1/tex"
for png in "$out/assets/tex/"*.png; do
    "$N64_INST/bin/mksprite" --format CI4 --output "$out/fs/t1/tex" "$png" >/dev/null
done
make -C n64/engine -j8 BUILD_DIR="$out/obj" FS_ROOT="$out/fs" "$component.z64" > "$out/build.log" 2>&1
mv "n64/engine/$component.z64" "$out/$rom_name.z64"
shasum -a 256 "$out/temple.bin" "$out/$rom_name.z64" "$out/assets/"*.bin > "$out/hashes.txt"
python3 scripts/n64/run_ares.py "$out/$rom_name.z64" "$out/ares" --timeout 900 > "$out/ares.json"
python3 n64/tools/campaign_log.py "$out/ares/log.txt" "$out/rom.csv" "$out/rom-entities.csv" > "$out/extract.log"
python3 n64/tools/compare_replay.py "$out/host.csv" "$out/rom.csv" > "$out/parity.json"
if [[ $component == n5_t2 ]]; then
    python3 n64/tools/check_t2.py "$host_check" "$out/ares/log.txt" "$out/host-entities.csv" "$out/rom.csv" "$out/rom-entities.csv" > "$out/t2.json"
elif [[ $component == n5_conveyor ]]; then
    python3 n64/tools/check_conveyor.py "$out/host.log" "$out/ares/log.txt" "$out/host-entities.csv" "$out/rom.csv" > "$out/conveyor.json"
elif [[ $component == n5_rope ]]; then
    python3 n64/tools/check_bull_rope.py "$out/host.log" "$out/ares/log.txt" "$out/host-entities.csv" "$out/rom.csv" > "$out/bull-rope.json"
elif [[ $component == n5_appearance ]]; then
    python3 n64/tools/check_appearance.py "$out/host.log" "$out/ares/log.txt" "$out/host-entities.csv" "$out/rom.csv" > "$out/appearance.json"
else
    python3 n64/tools/check_swimming.py "$out/host.log" "$out/ares/log.txt" "$out/host-entities.csv" \
        --destination "$destination" > "$out/swimming.json"
fi
python3 n64/tools/check_audio_counters.py "$out/ares/log.txt" > "$out/audio.json"
echo "ok      normal T2 $component component: $out"
