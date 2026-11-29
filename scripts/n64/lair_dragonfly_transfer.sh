#!/usr/bin/env bash
# Earn the source note from its full normal-entry route, then play the tail on cartridge.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
campaign="$(cd "${1:?directory built by campaign_assets.sh}" && pwd -P)"
route="$(cd "$(dirname -- "${2:?complete source stage recording}")" && pwd -P)/$(basename -- "$2")"
label="${3:?fresh run label}"
[[ "$label" =~ ^[A-Za-z0-9][A-Za-z0-9._-]*$ ]] || exit 2
cd "$mr64_repo"
export PATH="$PWD/local/n64/venv/bin:$PATH"
out="$PWD/build/n64/campaign/$label"
case "${5:-lair}" in
    lair)
        source_dir=un; source_note=LAVALORD; target_note=DRAGONFLY; tail=lair-tail.bin
        target=n5_lair_dragonfly_transfer; inputs=38092; skip=37000 ;;
    dragonfly)
        source_dir=water; source_note=DRAGONFLY; target_note=MONKEY; tail=water-tail.bin
        target=n5_dragonfly_monkey_transfer; inputs=46729; skip=43000 ;;
    monkey)
        source_dir=platter; source_note=MONKEY; target_note=CIRCUS; tail=platter-tail.bin
        target=n5_monkey_circus_transfer; inputs=44800; skip=43000 ;;
    circus)
        source_dir=flingy; source_note=CIRCUS; target_note=SPIKES; tail=flingy-tail.bin
        target=n5_circus_spikes_transfer; inputs=40218; skip=36670 ;;
    spikes)
        source_dir=t2; source_note=SPIKES; target_note="RAT RACE"; tail=t2-tail.bin
        target=n5_spikes_rat_transfer; inputs=34835; skip=32835 ;;
    rat)
        source_dir=christ; source_note="RAT RACE"; target_note=HALLS; tail=christ-tail.bin
        target=n5_rat_halls_transfer; inputs=27131; skip=24832 ;;
    *) echo "Expected lair, dragonfly, monkey, circus, spikes or rat"; exit 2 ;;
esac
run_transfer() {
    local run
    run="$(mktemp -d "$out/run.XXXXXX")"
    echo "$run"
    mkdir -p "$run/saves/Nintendo 64"
    pak="$run/saves/Nintendo 64/$target.pak"
    cp "$out/seed.pak" "$pak"
    python3 scripts/n64/run_ares.py "$out/$target.z64" "$run/ares" --timeout 300 \
        --save-memory --save-dir "$run/saves" --audio SDL > "$run/result.json"
    mkdir "$run/extracted"
    (cd "$run/extracted" && cpaktool extract "$pak")
    cmp "$out/notes/MR64.HB-$source_note.A" "$run/extracted/MR64.HB-$source_note.A"
    test -s "$run/extracted/MR64.HB-$target_note.A"
    python3 n64/tools/check_lair_dragonfly_transfer.py "$out/host.csv" "$run/ares/log.txt" "$campaign" --source "$source_dir" > "$run/transfer.json"
    cat "$run/transfer.json"
    python3 n64/tools/check_audio_counters.py "$run/ares/log.txt" > "$run/audio.json"
}

mode="${4:-all}"
case "$mode" in
    run) run_transfer; exit ;;
    all|prepare) ;;
    *) echo "Expected all, prepare or run" >&2; exit 2 ;;
esac
mkdir -p "$(dirname "$out")"
mkdir "$out"
mkdir "$out/notes"
mkdir "$out/fs"
cp -R "$campaign/staged/." "$out/fs/"
export MR64_START_FIRST=1 MR64_LEVEL_NAME="$source_dir" MR64_SIM_BINARY="$out/sim"
export MR64_SIM_LEVEL="$out/fs/$source_dir/level.bin" MR64_SIM_RECORDING="$route"
if [[ -z ${SDKROOT:-} ]] && command -v xcrun >/dev/null; then export SDKROOT="$(xcrun --sdk macosx --show-sdk-path)"; fi
bash scripts/n64/sim.sh "$out/sim.log" feedback </dev/null > "$out/sim-build.log"
MR64_SNAPSHOT_TICKS=$((skip+1)) MR64_SNAPSHOT_EXPORT="$out/notes/MR64.HB-$source_note.A" \
    python3 n64/tools/sim_feedback.py fixtures.temple_n64 "$out/replayed.bin" --assets "$out/fs/$source_dir" --max-ticks "$((inputs+1))" \
    --recording "$route" --inputs-from "$route" --trace "$out/host.csv" > "$out/host.log" 2>&1
cmp "$route" "$out/replayed.bin"
python3 - "$route" "$out/fs/$source_dir/$tail" "$inputs" "$skip" <<'PY'
from pathlib import Path
import struct, sys
raw = Path(sys.argv[1]).read_bytes()
inputs, skip = map(int, sys.argv[3:5])
if raw[:8] != b"MR64RP01" or len(raw) != 12+inputs*6 or struct.unpack_from(">I",raw,8)[0] != inputs:
    raise ValueError("Expected the complete normal-entry boss route")
Path(sys.argv[2]).write_bytes(raw[:8]+struct.pack(">I",inputs-skip)+raw[12+skip*6:])
PY
make -C "$out" -f "$PWD/n64/engine/Makefile" VPATH="$PWD/n64/engine" \
    BUILD_DIR="$out/obj" FS_ROOT="$out/fs" -j8 "$target.z64" > "$out/build.log" 2>&1
cpaktool format --size 32 "$out/seed.pak"
cpaktool add "$out/seed.pak" "$out/notes/MR64.HB-$source_note.A"
if [[ $mode == all ]]; then run_transfer; fi
