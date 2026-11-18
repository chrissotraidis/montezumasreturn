#!/usr/bin/env bash
# Earn a Temple checkpoint, save/reset/load, flush the owned virtual Pak,
# reboot ares and finish the identical controller input from that progress.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
cd "$mr64_repo"
label="${1:-pak-$(date +%Y%m%d-%H%M%S)}"
out="$mr64_repo/build/n64/campaign/$label"
[[ ! -e $out ]] || { echo "Choose a fresh run label: $out" >&2; exit 1; }
mkdir -p "$out"
git rev-parse HEAD > "$out/commit.txt"
git diff --stat > "$out/worktree.txt"
bash scripts/n64/doctor.sh > "$out/doctor.log"
bash scripts/n64/assets.sh t1 > "$out/assets.log"
bash scripts/n64/sim.sh "$out/sim.log" > "$out/sim-build.log" 2>&1
opening="$(mr64_campaign_opening)"
shasum -a 256 "$opening" > "$out/opening-hash.txt"
MR64_ENTITY_NAMES=SOUTHBRIDGE,NORTHBRIDGE python3 n64/tools/sim_feedback.py fixtures.temple_n64 \
    "$out/temple.bin" --trace "$out/host.csv" --entities "$out/host-entities.csv" \
    --dt-from build/n64/ref/temple-complete-1/campaign.csv \
    --inputs-from "$opening" --inputs-through 10000 > "$out/host.log" 2>&1
MR64_SNAPSHOT_TICKS=2500,6000,10000,18000,22000,24001,24550 MR64_ENTITY_NAMES=SOUTHBRIDGE,NORTHBRIDGE \
    python3 n64/tools/sim_feedback.py fixtures.temple_n64 "$out/snapshot-host.bin" \
    --trace "$out/snapshot-host.csv" --dt-from build/n64/ref/temple-complete-1/campaign.csv \
    --inputs-from "$opening" --inputs-through 10000 \
    > "$out/snapshot-host.log" 2>&1
python3 n64/tools/compare_replay.py "$out/host.csv" "$out/snapshot-host.csv" > "$out/snapshot-host-parity.json"
cmp "$out/temple.bin" "$out/snapshot-host.bin"
cp "$out/temple.bin" build/n64/fs/t1/temple.bin
python3 - <<'PY'
from pathlib import Path
import struct
Path('build/n64/fs/t1/pak-probe.bin').write_bytes(struct.pack('>I',1))
PY
bash scripts/n64/build.sh campaign > "$out/write-build.log" 2>&1
shasum -a 256 build/n64/rom/n4_pak.z64 build/n64/fs/t1/*.bin \
    build/n64/fs/t1/music/*.wav64 build/n64/fs/t1/effects/*.wav64 > "$out/write-hashes.txt"
python3 scripts/n64/run_ares.py build/n64/rom/n4_pak.z64 "$out/write" --timeout 900 \
    --save-memory --save-dir "$out/pak" > "$out/write.json"
python3 n64/tools/campaign_log.py "$out/write/log.txt" "$out/write.csv" "$out/write-entities.csv"
python3 n64/tools/compare_replay.py "$out/host.csv" "$out/write.csv" > "$out/write-parity.json"
reference=build/n64/ref/temple-full-2
python3 n64/tools/check_campaign.py "$reference/campaign.csv" "$out/write.csv" \
    --reference-entities "$reference/entities.csv" --actual-entities "$out/write-entities.csv" > "$out/native-order.json"
python3 n64/tools/check_regeneration.py "$reference/campaign.csv" "$out/write.csv" \
    --reference-entities "$reference/entities.csv" --actual-entities "$out/write-entities.csv" > "$out/regeneration.json"
python3 n64/tools/check_audio_counters.py "$out/write/log.txt" > "$out/write-audio.json"
image="$out/pak/Nintendo 64/n4_pak.pak"
[[ -f $image ]] || { echo "FAIL no persisted Controller Pak" >&2; exit 1; }
cp "$image" "$out/checkpoint-written.pak"
shasum -a 256 "$image" > "$out/pak-before.txt"
python3 - "$out" <<'PY'
import csv,struct,sys
from pathlib import Path
out=Path(sys.argv[1])
Path('build/n64/fs/t1/pak-probe.bin').write_bytes(struct.pack('>I',2))
with (out/'host.csv').open() as f:
    reader=csv.DictReader(f); fields=reader.fieldnames
    rows=[r for r in reader if int(r['tick'])>=24001]
with (out/'expected-reboot.csv').open('w',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerows(rows)
PY
bash scripts/n64/build.sh campaign > "$out/read-build.log" 2>&1
shasum -a 256 build/n64/rom/n4_pak.z64 > "$out/read-hashes.txt"
python3 scripts/n64/run_ares.py build/n64/rom/n4_pak.z64 "$out/read" --timeout 180 \
    --save-dir "$out/pak" > "$out/read.json"
python3 n64/tools/campaign_log.py "$out/read/log.txt" "$out/read.csv" "$out/read-entities.csv"
python3 n64/tools/compare_replay.py "$out/expected-reboot.csv" "$out/read.csv" > "$out/reboot-parity.json"
python3 n64/tools/check_audio_counters.py "$out/read/log.txt" > "$out/read-audio.json"
cmp "$image" "$out/checkpoint-written.pak"
shasum -a 256 "$image" > "$out/pak-after.txt"
echo "ok      Controller Pak checkpoint round-trip, persisted reboot and Temple completion: $out"
