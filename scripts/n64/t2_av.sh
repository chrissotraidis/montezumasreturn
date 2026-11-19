#!/usr/bin/env bash
# Measure the full normal T2 tape from an existing component run.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
cd "$mr64_repo"
base="$mr64_repo/build/n64/level-runs/${1:?component run label}"
out="$mr64_repo/build/n64/level-runs/${2:?fresh AV run label}"
[[ -f $base/temple.bin && ! -e $out ]] || { echo "Expected an existing component and a fresh AV label" >&2; exit 1; }
mkdir -p "$out/fs/t1"
cp -R "$base/fs/t1/." "$out/fs/t1/"
git rev-parse HEAD > "$out/commit.txt"
git diff --stat > "$out/worktree.txt"
make -C n64/engine -j8 BUILD_DIR="$out/obj" FS_ROOT="$out/fs" n5_t2_av.z64 > "$out/build.log" 2>&1
mv n64/engine/n5_t2_av.z64 "$out/t2-av.z64"
shasum -a 256 "$out/t2-av.z64" "$out/fs/t1/"*.bin > "$out/hashes.txt"
python3 scripts/n64/run_ares.py "$out/t2-av.z64" "$out/ares" --timeout 1500 --video-sync --audio "${MR64_AUDIO_DRIVER:-CoreAudio}" > "$out/ares.json"
python3 n64/tools/campaign_log.py "$out/ares/log.txt" "$out/rom.csv" "$out/rom-entities.csv" > "$out/extract.log"
python3 n64/tools/compare_replay.py "$base/host.csv" "$out/rom.csv" > "$out/parity.json"
python3 n64/tools/check_profile.py "$out/ares/log.txt" --completion 'ok direct level factory exit' > "$out/profile.json"
python3 n64/tools/check_residency.py "$base/assets" "$out/ares/log.txt" > "$out/residency.json"
python3 n64/tools/check_audio_counters.py "$out/ares/log.txt" > "$out/audio.json"
python3 n64/tools/av_log.py "$out/ares/log.txt" "$out/captures" > "$out/captures.json"
echo "ok      full normal T2 AV: $out"
