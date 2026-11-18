#!/usr/bin/env bash
# Isolated synthetic player-effect capture; never gameplay input evidence.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
cd "$mr64_repo"
label="${1:-effects-$(date +%Y%m%d-%H%M%S)}"
role="${2:-0}"
out="$mr64_repo/build/n64/campaign/$label"
[[ ! -e $out ]] || { echo "Choose a fresh run label: $out" >&2; exit 1; }
mkdir -p "$out"
git rev-parse HEAD > "$out/commit.txt"
git diff --stat > "$out/worktree.txt"
bash scripts/n64/doctor.sh > "$out/doctor.log"
bash scripts/n64/assets.sh t1 > "$out/assets.log"
python3 - "$role" <<'PY'
from pathlib import Path
import struct,sys
role=int(sys.argv[1]); assert 0<=role<21
Path('build/n64/fs/t1/effects-probe.bin').write_bytes(struct.pack('>I',role))
PY
bash scripts/n64/build.sh campaign > "$out/build.log" 2>&1
cp build/n64/assets/t1/effects.json "$out/conversion.json"
shasum -a 256 build/n64/rom/n4_effects.z64 build/n64/fs/t1/effects.bin build/n64/fs/t1/effects/*.wav64 > "$out/hashes.txt"
python3 scripts/n64/run_ares.py build/n64/rom/n4_effects.z64 "$out/ares" --timeout 180 \
    --audio "${MR64_AUDIO_DRIVER:-CoreAudio}" --video-sync > "$out/ares.json"
python3 n64/tools/audio_log.py "$out/ares/log.txt" "$out/ai.wav" > "$out/ai.json"
python3 n64/tools/check_effect_capture.py build/n64/assets/t1 "$out/ai.wav" --role "$role" > "$out/waveform.json"
python3 n64/tools/check_audio_counters.py "$out/ares/log.txt" > "$out/audio-counters.json"
echo "ok      synthetic isolated effect, AI capture and waveform: $out"
