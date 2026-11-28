#!/usr/bin/env bash
# Prepare private test Pak copies and an instrumented assembled cartridge, or
# run one of the two cold boots independently through the shared emulator lock.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
export PATH="$mr64_repo/local/n64/venv/bin:$PATH"
mode=${1:?prepare or run}
out=${2:?private output directory}
if [[ $mode == prepare ]]; then
    assets="$(cd "${3:?assembled staged filesystem}" && pwd -P)"
    notes="$(cd "${4:?source directory of private DWAYZ and CANNY notes}" && pwd -P)"
    mkdir "$out"
    out="$(cd "$out" && pwd -P)"
    make -C "$out" -f "$mr64_repo/n64/engine/Makefile" VPATH="$mr64_repo/n64/engine" \
        FS_ROOT="$assets" BUILD_DIR="$out/obj" -j8 n5_campaign_cold_pak.z64 > "$out/build.log" 2>&1
    for phase in success rollback; do
        fixture="$out/$phase"
        mkdir -p "$fixture/notes" "$fixture/extracted"
        cp "$notes/MR64.HB-TEMPLE.A" "$notes/MR64.HB-CAT CAVES.A" "$fixture/notes/"
        if [[ $phase == rollback ]]; then
            python3 - "$fixture/notes/MR64.HB-CAT CAVES.A" <<'PY'
import sys
from pathlib import Path
p=Path(sys.argv[1])
data=bytearray(p.read_bytes())
data[-1]^=1
p.write_bytes(data)
PY
        fi
        cpaktool format --size 32 "$fixture/seed.pak" > "$fixture/format.log"
        cpaktool add "$fixture/seed.pak" "$fixture/notes/"* > "$fixture/add.log"
        cpaktool test "$fixture/seed.pak" > "$fixture/test.log"
        (cd "$fixture/extracted" && cpaktool extract "$fixture/seed.pak" > "$fixture/extract.log")
        for note in "$fixture/notes/"*; do cmp "$note" "$fixture/extracted/${note##*/}"; done
    done
elif [[ $mode == run ]]; then
    phase=${3:?success or rollback}
    [[ $phase == success || $phase == rollback ]] || exit 2
    fixture="$(cd "$out/$phase" && pwd -P)"
    rom="$(cd "$out" && pwd -P)/n5_campaign_cold_pak.z64"
    run="$(mktemp -d "$fixture/run.XXXXXX")"
    mkdir -p "$run/saves/Nintendo 64"
    image="$run/saves/Nintendo 64/n5_campaign_cold_pak.pak"
    cp "$fixture/seed.pak" "$image"
    echo "Cold boot $phase in $run"
    python3 "$mr64_repo/scripts/n64/run_ares.py" "$rom" "$run/ares" --timeout 180 --audio SDL \
        --save-memory --save-dir "$run/saves" > "$run/result.json"
    cmp "$image" "$fixture/seed.pak"
    python3 "$mr64_repo/n64/tools/check_campaign_cold_pak.py" "$phase" "$run"
else
    echo "Expected prepare or run" >&2
    exit 2
fi
