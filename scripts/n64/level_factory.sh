#!/usr/bin/env bash
# Direct-level component proof, isolated from Temple's staged filesystem.
# Usage: bash scripts/n64/level_factory.sh LABEL ARCHIVE_STEM RECORD FIXTURE
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
cd "$mr64_repo"
label="${1:?fresh run label}"
archive="${2:?archive stem}"
record="${3:?LEV record}"
fixture="${4:?feedback fixture module}"
out="$mr64_repo/build/n64/level-runs/$label"
[[ ! -e $out ]] || { echo "Choose a fresh run label: $out" >&2; exit 1; }
mkdir -p "$out/fs/t1"
git rev-parse HEAD > "$out/commit.txt"
git diff --stat > "$out/worktree.txt"
bash scripts/n64/doctor.sh > "$out/doctor.log"
python3 n64/tools/mr64conv.py --level "$record" "local/retail-us/DATA/$archive.wpr" "$out/assets" > "$out/assets.log"
# sim.sh rebuilds the shared host executable; its default Temple diagnostic
# remains separate. The feedback run below reads only this isolated export.
bash scripts/n64/sim.sh "$out/sim-build.log" > "$out/sim-build-path.txt"
MR64_START_FIRST=1 MR64_LEVEL_NAME="${record%.*}" MR64_FACTORY_TRACE=1 \
MR64_ENTITY_NAMES="${MR64_ENTITY_NAMES:-}" \
    python3 n64/tools/sim_feedback.py "$fixture" "$out/temple.bin" \
    --assets "$out/assets" --recording build/n64/fs/t1/t1rec.bin \
    --trace "$out/host.csv" --entities "$out/host-entities.csv" > "$out/host.log" 2>&1
cp "$out/assets/"*.bin "$out/fs/t1/"
cp "$out/temple.bin" "$out/fs/t1/temple.bin"
cp -R "$out/assets/music" "$out/assets/effects" "$out/fs/t1/"
mkdir -p "$out/fs/t1/tex"
for png in "$out/assets/tex/"*.png; do
    "$N64_INST/bin/mksprite" --format CI4 --output "$out/fs/t1/tex" "$png" >/dev/null
done
make -C n64/engine -j8 BUILD_DIR="$out/obj" FS_ROOT="$out/fs" n5_level.z64 > "$out/build.log" 2>&1
mv n64/engine/n5_level.z64 "$out/level.z64"
shasum -a 256 "$out/temple.bin" "$out/level.z64" "$out/assets/"*.bin > "$out/hashes.txt"
python3 scripts/n64/run_ares.py "$out/level.z64" "$out/ares" --timeout 900 > "$out/ares.json"
python3 n64/tools/campaign_log.py "$out/ares/log.txt" "$out/rom.csv" "$out/rom-entities.csv" > "$out/extract.log"
python3 n64/tools/compare_replay.py "$out/host.csv" "$out/rom.csv" > "$out/parity.json"
python3 n64/tools/check_factory_lifecycle.py "$out/host.log" "$out/ares/log.txt" > "$out/lifecycle.json"
python3 n64/tools/check_audio_counters.py "$out/ares/log.txt" > "$out/audio.json"
echo "ok      direct-level factory component: $out"
