#!/usr/bin/env bash
# Stream ordinary fixed-clock controller recordings through the assembled front end.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
campaign="$(cd "${1:?campaign asset directory}" && pwd -P)"
temple="$(cd "${2:?temple_live_finish output}" && pwd -P)"
cat_route="$(cd "${3:?fixed-clock Cat directory with input.bin and host.csv}" && pwd -P)"
lair="$(cd "${4:?live_lair output}" && pwd -P)"
label="${5:?fresh label}"
[[ $label =~ ^[A-Za-z0-9][A-Za-z0-9._-]*$ ]] || exit 2
cd "$mr64_repo"
export PATH="$PWD/local/n64/venv/bin:$PATH"
out="$PWD/build/n64/campaign/$label"
target=n5_live_chain.z64
levels=(t1 rec un)
traces=("$temple/host.csv" "$cat_route/host.csv" "$lair/host.csv")
if [[ -n ${7:-} ]]; then
    water="$(cd "$7" && pwd -P)"
    target=n5_live_dragonfly_chain.z64
    levels+=(water)
    traces+=("$water/host.csv")
fi
case "${6:-all}" in
    prepare|all)
        mkdir -p "$(dirname "$out")"
        mkdir "$out"
        cp -R "$campaign/staged" "$out/fs"
        cp "$temple/fs/t1/temple.bin" "$out/fs/t1/live-route.bin"
        cp "$cat_route/input.bin" "$out/fs/rec/live-route.bin"
        cp "$lair/fs/un/lair.bin" "$out/fs/un/live-route.bin"
        if [[ -n ${water:-} ]]; then cp "$water/input.bin" "$out/fs/water/live-route.bin"; fi
        make -C "$out" -f "$PWD/n64/engine/Makefile" VPATH="$PWD/n64/engine" \
            FS_ROOT="$out/fs" BUILD_DIR="$out/obj" -j8 "$target" >"$out/build.log" 2>&1
        [[ ${6:-all} != prepare ]] || exit 0 ;;
    run) ;;
    *) exit 2 ;;
esac
run="$(mktemp -d "$out/run.XXXXXX")"
echo "$run"
python3 scripts/n64/run_ares.py "$out/$target" "$run/ares" --timeout 4200 --audio SDL > "$run/result.json"
python3 n64/tools/check_live_chain.py "$run/ares/log.txt" "${traces[@]}" >"$run/chain.json"
python3 n64/tools/check_audio_counters.py "$run/ares/log.txt" >"$run/audio.json"
for i in "${!levels[@]}"; do
    level=${levels[$i]}
    python3 n64/tools/check_music_order.py "$campaign/converted/$level" "${traces[$i]}" "$run/ares/log.txt" \
        --campaign-stage "$level" >"$run/music-$level.json"
done
cat "$run/chain.json"
