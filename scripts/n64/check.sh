#!/usr/bin/env bash
# N64 milestone checks: build, deterministic conversion, and every test ROM in ares.
# Usage: scripts/n64/check.sh [run-label]
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
label="${1:-check-$(date +%Y%m%d-%H%M%S)}"
runs="$mr64_repo/build/n64/runs/$label"
"$mr64_repo/scripts/n64/doctor.sh" >/dev/null
"$mr64_repo/scripts/n64/assets.sh" t1 >/dev/null
first="$(shasum -a 256 "$mr64_repo/build/n64/assets/t1/level.bin" | cut -d' ' -f1)"
python3 "$mr64_repo/n64/tools/mr64conv.py" "$mr64_repo/local/retail-us/DATA/t1.wpr" "$runs/convert-again" >/dev/null
second="$(shasum -a 256 "$runs/convert-again/level.bin" | cut -d' ' -f1)"
[[ $first == "$second" ]] || { echo "FAIL conversion differs: $first $second" >&2; exit 1; }
echo "ok      conversion repeatable $first"
"$mr64_repo/scripts/n64/build.sh" all levels >/dev/null
status=0
for rom in "$mr64_rom_dir"/*.z64; do
    name="$(basename "$rom" .z64)"
    if python3 "$mr64_repo/scripts/n64/run_ares.py" "$rom" "$runs/$name" --timeout 90 >/dev/null; then
        printf 'ok      %s %s\n' "$name" "$(jq -r .done "$runs/$name/result.json")"
    else
        printf 'FAIL    %s %s\n' "$name" "$(jq -r .done "$runs/$name/result.json")"
        status=1
    fi
done
echo "runs: $runs"
exit $status
