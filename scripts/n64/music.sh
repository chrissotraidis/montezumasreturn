#!/usr/bin/env bash
# Capture and check the actual N64 AI-buffer output of live Temple music.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
cd "$mr64_repo"
label="${1:-music-$(date +%Y%m%d-%H%M%S)}"
track="${2:-ARRIBA.XMI}"
seconds="${3:-8}"
offset="${4:-0}"
out="$mr64_repo/build/n64/campaign/$label"
[[ ! -e $out ]] || { echo "Choose a fresh run label: $out" >&2; exit 1; }
mkdir -p "$out"
git rev-parse HEAD > "$out/commit.txt"
git diff --stat > "$out/worktree.txt"
bash scripts/n64/doctor.sh > "$out/doctor.log"
bash scripts/n64/assets.sh t1 > "$out/assets.log"
if [[ $# -gt 1 ]]; then
    # Synthetic cue/timing fixture for a chosen codec loop; never gameplay evidence.
    python3 - "$track" "$seconds" "$offset" "$out" <<'PY'
import json, struct, sys
from pathlib import Path
track, seconds, offset, output = sys.argv[1:]
seconds, offset = float(seconds), float(offset)
assert 0 <= offset and offset + 4.01 < seconds <= 480
metadata = json.loads(Path('build/n64/assets/t1/music.json').read_text())
index = next(i for i, row in enumerate(metadata['tracks']) if row['name'] == track.upper())
path = Path('build/n64/fs/t1/music.bin')
data = bytearray(path.read_bytes())
struct.pack_into('>h', data, 16, index)
path.write_bytes(data)
Path('build/n64/fs/t1/music-probe.bin').write_bytes(struct.pack('>8sII', b'MR64MP01', round(seconds/.016), round(offset*1000)))
Path(output, 'fixture.json').write_text(json.dumps(dict(synthetic_cue=True, track=track,
    seconds=seconds, capture_offset=offset), indent=2) + '\n')
PY
fi
# The live probe needs no controller recording in DragonFS.
bash scripts/n64/build.sh campaign > "$out/build.log" 2>&1
cp build/n64/assets/t1/music.json "$out/conversion.json"
shasum -a 256 build/n64/rom/n4_music.z64 build/n64/fs/t1/music.bin build/n64/fs/t1/music/*.wav64 > "$out/hashes.txt"
if [[ ${MR64_VIDEO_SYNC:-0} == 1 ]]; then
    python3 scripts/n64/run_ares.py build/n64/rom/n4_music.z64 "$out/ares" --timeout 180 \
        --audio "${MR64_AUDIO_DRIVER:-CoreAudio}" --video-sync > "$out/ares.json"
else
    python3 scripts/n64/run_ares.py build/n64/rom/n4_music.z64 "$out/ares" --timeout 180 \
        --audio "${MR64_AUDIO_DRIVER:-CoreAudio}" > "$out/ares.json"
fi
python3 n64/tools/audio_log.py "$out/ares/log.txt" "$out/ai.wav" > "$out/ai.json"
python3 n64/tools/check_music_capture.py build/n64/assets/t1 "$out/ai.wav" --track "$track" --offset "$offset" > "$out/waveform.json"
python3 n64/tools/check_audio_counters.py "$out/ares/log.txt" > "$out/audio-counters.json"
echo "ok      original room music, AI capture, continuity and waveform: $out"
