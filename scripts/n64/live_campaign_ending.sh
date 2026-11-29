#!/usr/bin/env bash
# From an earned Rat or Monkey note, play each remaining stage and the ending.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
stage="${1:?rat or monkey}"
campaign="$(cd "${2:?directory from campaign_assets.sh}" && pwd -P)"
transfer="$(cd "${3:?directory from the selected stage transfer}" && pwd -P)"
label="${4:?fresh build label}"
[[ $label =~ ^[A-Za-z0-9][A-Za-z0-9._-]*$ ]] || exit 2
shift 4
case "$stage" in
    rat) entry=christ; target=n5_halls_live_ending; levels=(wood) ;;
    monkey) entry=platter; target=n5_second_half_ending; levels=(flingy t2 christ wood) ;;
    *) exit 2 ;;
esac
[[ $# -eq ${#levels[@]} ]] || { echo "Supply one input.bin and host.csv directory for each complete stage: ${levels[*]}" >&2; exit 2; }
routes=()
for route in "$@"; do routes+=("$(cd "$route" && pwd -P)"); done
cd "$mr64_repo"
export PATH="$PWD/local/n64/venv/bin:$PATH"
out="$PWD/build/n64/campaign/$label"
mkdir -p "$(dirname "$out")"
mkdir "$out"
cp -R "$campaign/staged" "$out/fs"
cp "$transfer/fs/$entry/$entry-tail.bin" "$out/fs/$entry/live-route.bin"
traces=("$transfer/host.csv")
for i in "${!levels[@]}"; do
    cp "${routes[$i]}/input.bin" "$out/fs/${levels[$i]}/live-route.bin"
    traces+=("${routes[$i]}/host.csv")
done
make -C "$out" -f "$PWD/n64/engine/Makefile" VPATH="$PWD/n64/engine" \
    FS_ROOT="$out/fs" BUILD_DIR="$out/obj" -j8 "$target.z64" >"$out/build.log" 2>&1
run="$(mktemp -d "$out/run.XXXXXX")"
mkdir -p "$run/saves/Nintendo 64"
cp "$transfer/seed.pak" "$run/saves/Nintendo 64/$target.pak"
python3 scripts/n64/run_ares.py "$out/$target.z64" "$run/ares" --timeout 6600 \
    --save-memory --save-dir "$run/saves" --audio SDL >"$run/result.json"
python3 n64/tools/check_live_chain.py --ending-start "$stage" "$run/ares/log.txt" "${traces[@]}" >"$run/chain.json"
cat "$run/chain.json"
