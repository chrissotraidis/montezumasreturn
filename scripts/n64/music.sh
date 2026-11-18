#!/usr/bin/env bash
# Capture and check the actual N64 AI-buffer output of live Temple music.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
cd "$mr64_repo"
label="${1:-music-$(date +%Y%m%d-%H%M%S)}"
out="$mr64_repo/build/n64/campaign/$label"
[[ ! -e $out ]] || { echo "Choose a fresh run label: $out" >&2; exit 1; }
mkdir -p "$out"
git rev-parse HEAD > "$out/commit.txt"
git diff --stat > "$out/worktree.txt"
bash scripts/n64/doctor.sh > "$out/doctor.log"
bash scripts/n64/assets.sh t1 > "$out/assets.log"
# The live probe needs no controller recording in DragonFS.
bash scripts/n64/build.sh campaign > "$out/build.log" 2>&1
cp build/n64/assets/t1/music.json "$out/conversion.json"
shasum -a 256 build/n64/rom/n4_music.z64 build/n64/fs/t1/music.bin build/n64/fs/t1/music/*.wav64 > "$out/hashes.txt"
python3 scripts/n64/run_ares.py build/n64/rom/n4_music.z64 "$out/ares" --timeout 180 \
    --audio "${MR64_AUDIO_DRIVER:-CoreAudio}" > "$out/ares.json"
python3 n64/tools/audio_log.py "$out/ares/log.txt" "$out/ai.wav" > "$out/ai.json"
python3 n64/tools/check_music_capture.py build/n64/assets/t1 "$out/ai.wav" > "$out/waveform.json"
python3 - "$out" <<'PY'
import json, re, sys
from pathlib import Path
out = Path(sys.argv[1])
log = (out / "ares/log.txt").read_text()
match = re.search(r"MR64 audio frames=(\d+) peak=(\d+) clipped=(\d+) rms=([\d.]+) pump_worst_us=(\d+) underruns=(\d+)", log)
assert match, "audio counters missing"
assert int(match[1]) > 0 and int(match[2]) > 0 and int(match[3]) == 0 and int(match[6]) == 0, match[0]
capture = json.loads((out / "ai.json").read_text())
assert capture["peak"] > 0 and capture["clipped"] == 0 and capture["frames"] == 128000, capture
(out / "audio-counters.json").write_text(json.dumps(dict(frames=int(match[1]), peak=int(match[2]),
    clipped=int(match[3]), rms=float(match[4]), pump_worst_us=int(match[5]), underruns=int(match[6])), indent=2) + "\n")
PY
echo "ok      original room music, AI capture, continuity and waveform: $out"
