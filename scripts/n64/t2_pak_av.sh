#!/usr/bin/env bash
# Measure full normal T2 including two earned Pak writes and a round trip.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
cd "$mr64_repo"
base="$mr64_repo/build/n64/level-runs/${1:?component run label}"
out="$mr64_repo/build/n64/level-runs/${2:?fresh AV run label}"
[[ -f $base/temple.bin && ! -e $out ]] || { echo "Expected an existing component and a fresh AV label" >&2; exit 1; }
mkdir -p "$out/fs/t1"
cp -R "$base/fs/t1/." "$out/fs/t1/"
python3 - "$out/fs/t1/pak-probe.bin" "$base/host.csv" <<'PYCODE'
import csv,struct,sys
from pathlib import Path
with open(sys.argv[2]) as f:
    attached=[r for r in csv.DictReader(f) if r['room']=='ENDOR' and r['locomotion']=='4' and r['checkpoint']=='1' and int(r['lives'])>0]
assert len(attached)>=30 and all(int(r['tick'])==int(attached[0]['tick'])+i for i,r in enumerate(attached[:30]))
row=attached[29]
Path(sys.argv[1]).write_bytes(struct.pack('>5I',1,int(row['tick'])-1,int(row['score']),int(row['treasure']),2))
PYCODE
git rev-parse HEAD > "$out/commit.txt"
git diff --stat > "$out/worktree.txt"
make -C n64/engine -j8 BUILD_DIR="$out/obj" FS_ROOT="$out/fs" n5_t2_pak_av.z64 > "$out/build.log" 2>&1
mv n64/engine/n5_t2_pak_av.z64 "$out/t2-pak-av.z64"
shasum -a 256 "$out/t2-pak-av.z64" "$out/fs/t1/"*.bin > "$out/hashes.txt"
python3 scripts/n64/run_ares.py "$out/t2-pak-av.z64" "$out/ares" --timeout 1500 --save-memory --save-dir "$out/pak" --video-sync --audio "${MR64_AUDIO_DRIVER:-SDL}" > "$out/ares.json"
python3 n64/tools/campaign_log.py "$out/ares/log.txt" "$out/rom.csv" "$out/rom-entities.csv" > "$out/extract.log"
python3 n64/tools/compare_replay.py "$base/host.csv" "$out/rom.csv" > "$out/parity.json"
python3 n64/tools/check_profile.py "$out/ares/log.txt" --completion 'ok direct level factory exit' > "$out/profile.json"
python3 n64/tools/check_residency.py "$base/assets" "$out/ares/log.txt" > "$out/residency.json"
python3 n64/tools/check_audio_counters.py "$out/ares/log.txt" > "$out/audio.json"
python3 n64/tools/av_log.py "$out/ares/log.txt" "$out/captures" > "$out/captures.json"
python3 - "$out/ares/log.txt" <<'PYCODE'
import re,sys
from pathlib import Path
s=Path(sys.argv[1]).read_text()
assert s.count("MR64 pak sentinel preserved=512")==2
saved=re.search(r"pak roundtrip generation=2 bytes=(\d+)",s)
assert saved and 40<int(saved[1])<=14336
PYCODE
echo "ok      full normal T2 Pak AV: $out"
