#!/usr/bin/env bash
# Build the private interactive component and verify its ordinary menu path.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
cd "$mr64_repo"
base="$mr64_repo/build/n64/level-runs/${1:?component run label}"
out="$mr64_repo/build/n64/level-runs/${2:?fresh controls run label}"
[[ -d $base/fs/t1 && ! -e $out ]] || { echo "Expected existing component assets and a fresh label" >&2; exit 1; }
mkdir -p "$out/fs/t1"
cp -R "$base/fs/t1/." "$out/fs/t1/"
git rev-parse HEAD > "$out/commit.txt"
git diff --stat > "$out/worktree.txt"
make -C n64/engine -j8 BUILD_DIR="$out/obj" FS_ROOT="$out/fs" n5_t2_controls.z64 n5_t2_play.z64 > "$out/build.log" 2>&1
mv n64/engine/n5_t2_controls.z64 "$out/t2-controls.z64"
mv n64/engine/n5_t2_play.z64 "$out/t2-play.z64"
shasum -a 256 "$out/t2-controls.z64" "$out/t2-play.z64" "$out/fs/t1/"*.bin > "$out/hashes.txt"
python3 scripts/n64/run_ares.py "$out/t2-controls.z64" "$out/ares" --timeout 180 > "$out/ares.json"
python3 n64/tools/check_audio_counters.py "$out/ares/log.txt" > "$out/audio.json"
echo "ok      T2 synthetic joypad pause/resume/restart: $out"
