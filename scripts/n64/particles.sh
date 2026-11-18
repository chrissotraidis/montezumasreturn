#!/usr/bin/env bash
# Real opening controls kill both eagles; observe finite physical feather bursts.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
cd "$mr64_repo"
label="${1:?fresh run label}"
out="$mr64_repo/build/n64/campaign/$label"
[[ ! -e $out ]] || { echo "Choose a fresh label: $out" >&2; exit 1; }
opening="$(mr64_campaign_opening)"
mkdir -p "$out"
git rev-parse HEAD > "$out/commit.txt"
git diff --stat > "$out/worktree.txt"
bash scripts/n64/assets.sh t1 > "$out/assets.log"
bash scripts/n64/sim.sh "$out/sim.log"
MR64_PARTICLE_TRACE=1 MR64_EVENT_TRACE=1 python3 n64/tools/sim_feedback.py fixtures.temple_n64 "$out/temple.bin" \
    --inputs-from "$opening" --max-ticks 5000 --trace "$out/host.csv" --entities "$out/host-entities.csv" > "$out/host.log" 2>&1
cp "$out/temple.bin" build/n64/fs/t1/temple.bin
bash scripts/n64/build.sh particles > "$out/build.log" 2>&1
shasum -a 256 "$opening" "$out/temple.bin" build/n64/fs/t1/*.bin build/n64/rom/n4_particles.z64 > "$out/hashes.txt"
python3 scripts/n64/run_ares.py build/n64/rom/n4_particles.z64 "$out/ares" --timeout 600 > "$out/ares.json"
python3 n64/tools/campaign_log.py "$out/ares/log.txt" "$out/rom.csv" "$out/rom-entities.csv"
python3 n64/tools/compare_replay.py "$out/host.csv" "$out/rom.csv" > "$out/parity.json"
python3 n64/tools/check_particle_replay.py "$out/host.log" "$out/ares/log.txt" > "$out/particles.json"
python3 n64/tools/check_audio_counters.py "$out/ares/log.txt" > "$out/audio-counters.json"
echo "ok      finite feather gameplay proof: $out"
