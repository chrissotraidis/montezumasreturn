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
for bundle in objects events actors portals animations animprog gameplay music effects saveid factories particles combat; do
    cmp -s "$mr64_repo/build/n64/assets/t1/$bundle.bin" "$runs/convert-again/$bundle.bin" || {
        echo "FAIL conversion differs: $bundle.bin" >&2; exit 1;
    }
done
for bundle in swimming bumpers inventory forces; do
    a="$mr64_repo/build/n64/assets/t1/$bundle.bin"
    b="$runs/convert-again/$bundle.bin"
    if [[ -f $a || -f $b ]]; then
        cmp -s "$a" "$b" || { echo "FAIL optional conversion differs: $bundle.bin" >&2; exit 1; }
    fi
done
diff -qr "$mr64_repo/build/n64/assets/t1/music" "$runs/convert-again/music" >/dev/null || {
    echo "FAIL conversion differs: streamed music" >&2; exit 1;
}
diff -qr "$mr64_repo/build/n64/assets/t1/effects" "$runs/convert-again/effects" >/dev/null || {
    echo "FAIL conversion differs: streamed effects" >&2; exit 1;
}
echo "ok      conversion repeatable (fourteen core bundles, optional gameplay bundles, music and effects; level $first)"
"$mr64_repo/scripts/n64/build.sh" all levels >/dev/null
status=0
# These are the targets rebuilt above. Full campaign probes are built and
# checked separately by temple.sh; do not run stale optional ROMs by glob.
for name in n0_triangle n1_room n2_walk n2b_walk n2c_walk n3_replay n4_walk; do
    rom="$mr64_rom_dir/$name.z64"
    if python3 "$mr64_repo/scripts/n64/run_ares.py" "$rom" "$runs/$name" --timeout 240 >/dev/null; then
        printf 'ok      %s %s\n' "$name" "$(jq -r .done "$runs/$name/result.json")"
    else
        printf 'FAIL    %s %s\n' "$name" "$(jq -r .done "$runs/$name/result.json")"
        status=1
    fi
    if [[ $name == n2* ]]; then
        if summary="$(python3 "$mr64_repo/n64/tools/check_walk.py" "$runs/$name/log.txt")"; then
            printf 'ok      %s walk %s\n' "$name" "$summary"
        else
            printf 'FAIL    %s walk %s\n' "$name" "$summary"
            status=1
        fi
    fi
    if [[ $name == n4_walk ]]; then
        # Objects and triggers (N4 in progress): reported, not yet a gate.
        printf 'info    %s %s %s\n' "$name" "$(python3 "$mr64_repo/n64/tools/check_walk.py" "$runs/$name/log.txt")" \
            "$(rg -o 'MR64 events fired=[0-9]+' "$runs/$name/log.txt" || true)"
    fi
done
# N3: the five routes in ares must stay within tolerance (docs/evidence/N3).
routes="$(python3 "$mr64_repo/n64/tools/segments.py" --length 80 --starts 3 443 253 2443 1893 \
    --n64-log "$runs/n3_replay/log.txt" | jq -c '{passed,segments}')"
if [[ $routes == '{"passed":5,"segments":5}' ]]; then
    printf 'ok      n3_replay routes %s\n' "$routes"
else
    printf 'FAIL    n3_replay routes %s\n' "$routes"
    status=1
fi
if bash "$mr64_repo/scripts/n64/render.sh" "$label-render"; then
    echo "ok      packed-room rendering and projection range"
else
    echo "FAIL    packed-room rendering and projection range"
    status=1
fi
if bash "$mr64_repo/scripts/n64/memory.sh" "$label-memory"; then
    echo "ok      transient allocation footprint"
else
    echo "FAIL    transient allocation footprint"
    status=1
fi
if bash "$mr64_repo/scripts/n64/idle.sh" "$label-idle"; then
    echo "ok      Temple live local performance"
else
    echo "FAIL    Temple live local performance"
    status=1
fi
"$mr64_repo/scripts/n64/sim.sh" "$runs/sim.log" >/dev/null
printf 'info    N3 whole recording (host) %s\n' "$(python3 "$mr64_repo/n64/tools/segments.py" --detail "$runs/segments.json" | jq -c '{passed,segments,median_error,p90_error}')"
echo "runs: $runs"
exit $status
