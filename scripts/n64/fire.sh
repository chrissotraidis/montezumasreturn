#!/usr/bin/env bash
# Key-only moving flame contact, through the real ten-substep player path.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
cd "$mr64_repo"
label="${1:-fire-$(date +%Y%m%d-%H%M%S)}"
out="$mr64_repo/build/n64/campaign/$label"
[[ ! -e $out ]] || { echo "Choose a fresh run label: $out" >&2; exit 1; }
mkdir -p "$out"
git rev-parse HEAD > "$out/commit.txt"
git diff --stat > "$out/worktree.txt"
bash scripts/n64/assets.sh t1 > "$out/assets.log"
python3 n64/tools/check_animation.py build/n64/assets/t1 > "$out/animation.json"
bash scripts/n64/sim.sh "$out/sim.log"
MR64_ATTACHMENT_ENTITIES=1 MR64_DAMAGE_TRACE=1 \
    python3 n64/tools/sim_feedback.py fixtures.torch_fire_contact "$out/temple.bin" \
    --trace "$out/host.csv" --entities "$out/host-entities.csv" > "$out/host.log" 2>&1
cp "$out/temple.bin" build/n64/fs/t1/temple.bin
bash scripts/n64/build.sh fire > "$out/build.log" 2>&1
shasum -a 256 "$out/temple.bin" build/n64/fs/t1/*.bin \
    build/n64/rom/n4_fire.z64 > "$out/hashes.txt"
python3 scripts/n64/run_ares.py build/n64/rom/n4_fire.z64 "$out/ares" \
    --timeout 180 > "$out/ares.json"
python3 n64/tools/campaign_log.py "$out/ares/log.txt" "$out/rom.csv" "$out/rom-entities.csv"
python3 n64/tools/compare_replay.py "$out/host.csv" "$out/rom.csv" > "$out/parity.json"
python3 n64/tools/check_fire_counters.py "$out/host.log" "$out/ares/log.txt" > "$out/fire-counters.json"
python3 n64/tools/check_audio_counters.py "$out/ares/log.txt" > "$out/audio-counters.json"
echo "ok      moving flame contact, zone counters and exact host/ROM replay: $out"
