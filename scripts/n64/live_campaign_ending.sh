#!/usr/bin/env bash
# Play to the ending from New Game or an earned Rat or Monkey note.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
stage="${1:?new, boss-map, bonus1, bonus2, bonus3, bonus4, bonus5, bonus6, bonus7, bonus8, bonus9, all-bonuses, rat or monkey}"
campaign="$(cd "${2:?directory from campaign_assets.sh}" && pwd -P)"
shift 2
if [[ $stage == rat || $stage == monkey ]]; then
    transfer="$(cd "${1:?directory from the selected stage transfer}" && pwd -P)"
    shift
fi
label="${1:?fresh build label}"
[[ $label =~ ^[A-Za-z0-9][A-Za-z0-9._-]*$ ]] || exit 2
shift
case "$stage" in
    new|boss-map) target=n5_full_campaign_ending
        if [[ $stage == boss-map ]]; then
            [[ -f $campaign/staged/woodx/saveid.bin ]] || { echo "Supply the boss-starts assembly" >&2; exit 2; }
            target=n5_full_boss_map
        fi
        levels=(t1 rec un water platter flingy t2 christ wood) ;;
    all-bonuses)
        cold=n5_all_bonuses_cold; target=n5_all_bonuses
        levels=(t1 bonus1 rec bonus2 un bonus3 water bonus4 platter bonus5 flingy bonus6 t2 bonus7 christ bonus9 wood bonus8) ;;
    bonus1) cold=n5_temple_bonus_cold; target=n5_earned_temple_bonus; levels=(t1 bonus1) ;;
    bonus2) cold=n5_cat_bonus_cold; target=n5_earned_cat_bonus; levels=(t1 rec bonus2) ;;
    bonus3) cold=n5_lair_bonus_cold; target=n5_earned_lair_bonus; levels=(t1 rec un bonus3) ;;
    bonus4) cold=n5_perfect_bonus_cold; target=n5_earned_dragonfly_bonus; levels=(t1 rec un water bonus4) ;;
    bonus5) cold=n5_monkey_bonus_cold; target=n5_earned_monkey_bonus; levels=(t1 rec un water platter bonus5) ;;
    bonus6) cold=n5_circus_bonus_cold; target=n5_earned_circus_bonus; levels=(t1 rec un water platter flingy bonus6) ;;
    bonus7) cold=n5_spikes_bonus_cold; target=n5_earned_spikes_bonus; levels=(t1 rec un water platter flingy t2 bonus7) ;;
    bonus8) cold=n5_halls_bonus_cold; target=n5_earned_halls_bonus; levels=(t1 rec un water platter flingy t2 christ wood bonus8) ;;
    bonus9) cold=n5_rat_bonus_cold; target=n5_earned_rat_bonus; levels=(t1 rec un water platter flingy t2 christ bonus9) ;;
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
traces=()
if [[ $stage == rat || $stage == monkey ]]; then
    cp "$transfer/fs/$entry/$entry-tail.bin" "$out/fs/$entry/live-route.bin"
    traces+=("$transfer/host.csv")
fi
for i in "${!levels[@]}"; do
    recording="${routes[$i]}/input.bin"
    if [[ ! -f $recording ]]; then
        case "${levels[$i]}" in
            t1) recording="${routes[$i]}/fs/t1/temple.bin" ;;
            un) recording="${routes[$i]}/fs/un/lair.bin" ;;
        esac
    fi
    cp "$recording" "$out/fs/${levels[$i]}/live-route.bin"
    traces+=("${routes[$i]}/host.csv")
done
targets=("$target.z64")
if [[ $stage == bonus[1-9] || $stage == all-bonuses ]]; then targets+=("$cold.z64"); fi
make -C "$out" -f "$PWD/n64/engine/Makefile" VPATH="$PWD/n64/engine" \
    FS_ROOT="$out/fs" BUILD_DIR="$out/obj" -j8 "${targets[@]}" >"$out/build.log" 2>&1
run="$(mktemp -d "$out/run.XXXXXX")"
mkdir -p "$run/saves/Nintendo 64"
if [[ $stage == rat || $stage == monkey ]]; then
    cp "$transfer/seed.pak" "$run/saves/Nintendo 64/$target.pak"
fi
audio=SDL
# This mode verifies controller states and saved history across eighteen routes.
if [[ $stage == all-bonuses ]]; then audio=None; fi
python3 scripts/n64/run_ares.py "$out/$target.z64" "$run/ares" --timeout 14400 \
    --save-memory --save-dir "$run/saves" --audio "$audio" >"$run/result.json"
scope=(--ending-start "$stage")
if [[ $stage == all-bonuses ]]; then scope=(--all-bonuses); fi
if [[ $stage == bonus1 ]]; then scope=(--earned-temple-bonus); fi
if [[ $stage == bonus2 ]]; then scope=(--earned-cat-bonus); fi
if [[ $stage == bonus3 ]]; then scope=(--earned-lair-bonus); fi
if [[ $stage == bonus5 ]]; then scope=(--earned-monkey-bonus); fi
if [[ $stage == bonus6 ]]; then scope=(--earned-circus-bonus); fi
if [[ $stage == bonus7 ]]; then scope=(--earned-spikes-bonus); fi
if [[ $stage == bonus8 ]]; then scope=(--earned-halls-bonus); fi
if [[ $stage == bonus9 ]]; then scope=(--earned-rat-bonus); fi
if [[ $stage == bonus4 ]]; then scope=(--earned-bonus); fi
if [[ $stage == bonus[1-9] || $stage == all-bonuses ]]; then
    mkdir -p "$run/cold-saves/Nintendo 64"
    original="$run/saves/Nintendo 64/$target.pak"
    copy="$run/cold-saves/Nintendo 64/$cold.pak"
    cp "$original" "$copy"
    python3 scripts/n64/run_ares.py "$out/$cold.z64" "$run/cold" --timeout 180 \
        --save-memory --save-dir "$run/cold-saves" --audio SDL >"$run/cold-result.json"
    cmp "$original" "$copy"
    scope+=(--cold-log "$run/cold/log.txt")
fi
python3 n64/tools/check_live_chain.py "${scope[@]}" "$run/ares/log.txt" "${traces[@]}" >"$run/chain.json"
if [[ $stage == new || $stage == boss-map ]]; then
    python3 n64/tools/check_chain_audio.py --require-ending-drain "$run/ares/log.txt" "$run/chain.json" >"$run/audio.json"
    for i in "${!levels[@]}"; do
        level=${levels[$i]}
        python3 n64/tools/check_music_order.py "$campaign/converted/$level" "${traces[$i]}" "$run/ares/log.txt" \
            --campaign-stage "$level" >"$run/music-$level.json"
    done
fi
cat "$run/chain.json"
