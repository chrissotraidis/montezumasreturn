#!/usr/bin/env bash
# Gameplay factory proof. A recorded opening is optional for guard and required
# for the Temple/gem fixtures until the FALL skull feedback policy is improved.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
cd "$mr64_repo"
kind="${1:?guard, gem or temple}"
label="${2:?fresh run label}"
opening="${3:-}"
out="$mr64_repo/build/n64/campaign/$label"
[[ ! -e $out ]] || { echo "Choose a fresh label: $out" >&2; exit 1; }
options=()
case "$kind" in
    guard) fixture=fixtures.torch_replacement; rom=n4_factory; target=factory
           export MR64_FACTORY_TARGET="${MR64_FACTORY_TARGET:-GCGEORGE}" ;;
    gem) fixture=fixtures.temple_secret_gem_n64; rom=n4_factory; target=factory ;;
    temple) fixture=fixtures.temple_n64; rom=n4_temple; target=campaign ;;
    *) echo "Unknown factory proof: $kind" >&2; exit 1 ;;
esac
if [[ ${MR64_FACTORY_DEPTH_PROBE:-0} == 1 ]]; then
    [[ $kind == guard ]] || { echo "Depth inspection currently uses the guard fixture" >&2; exit 1; }
    rom=n4_depth; target=depth; export MR64_DEPTH_TRACE=1
fi
if [[ $kind != guard ]]; then
    if [[ -z $opening ]]; then opening="$(mr64_campaign_opening)"; fi
    [[ -f $opening ]] || { echo "Supply the verified private opening recording" >&2; exit 1; }
    options+=(--inputs-from "$opening" --inputs-through 10000
              --dt-from build/n64/ref/temple-complete-1/campaign.csv)
fi
mkdir -p "$out"
git rev-parse HEAD > "$out/commit.txt"
git diff --stat > "$out/worktree.txt"
if [[ -n $opening ]]; then shasum -a 256 "$opening" > "$out/opening-hash.txt"; fi
bash scripts/n64/assets.sh t1 > "$out/assets.log"
bash scripts/n64/sim.sh "$out/sim.log"
# Keep Bash 3.2's empty-array nounset behavior out of guard runs.
if [[ $kind == guard ]]; then options=(--max-ticks 5000); fi
MR64_ENTITY_NAMES=SOUTHBRIDGE,NORTHBRIDGE MR64_FACTORY_TRACE=1 MR64_EVENT_TRACE=1 \
    python3 n64/tools/sim_feedback.py "$fixture" "$out/temple.bin" \
    --trace "$out/host.csv" --entities "$out/host-entities.csv" "${options[@]}" > "$out/host.log" 2>&1
if [[ $kind != temple ]]; then
    python3 n64/tools/check_factory_gameplay.py "$out/host.csv" "$out/host-entities.csv" \
        --kind "$kind" --target "${MR64_FACTORY_TARGET:-GCGEORGE}" > "$out/host-factory.json"
fi
if [[ $kind == temple ]]; then
    python3 n64/tools/check_campaign.py build/n64/ref/temple-full-2/campaign.csv "$out/host.csv" \
        --reference-entities build/n64/ref/temple-full-2/entities.csv \
        --actual-entities "$out/host-entities.csv" > "$out/host-order.json"
fi
cp "$out/temple.bin" build/n64/fs/t1/temple.bin
bash scripts/n64/build.sh "$target" > "$out/build.log" 2>&1
shasum -a 256 "$out/temple.bin" build/n64/fs/t1/*.bin "build/n64/rom/$rom.z64" > "$out/hashes.txt"
python3 scripts/n64/run_ares.py "build/n64/rom/$rom.z64" "$out/ares" --timeout 900 > "$out/ares.json"
python3 n64/tools/campaign_log.py "$out/ares/log.txt" "$out/rom.csv" "$out/rom-entities.csv"
python3 n64/tools/compare_replay.py "$out/host.csv" "$out/rom.csv" > "$out/parity.json"
if [[ $kind != temple ]]; then
    python3 n64/tools/check_factory_lifecycle.py "$out/host.log" "$out/ares/log.txt" > "$out/lifecycle.json"
    python3 n64/tools/check_sound_lineage.py build/n64/assets/t1 "$out/ares/log.txt" > "$out/sound-lineage.json"
    if [[ $rom == n4_depth ]]; then
        python3 n64/tools/check_body_depth_replay.py "$out/host.log" "$out/ares/log.txt" > "$out/body-depth.json"
        python3 n64/tools/check_strike_replay.py "$out/host.log" "$out/ares/log.txt" "$out/temple.bin" > "$out/strikes.json"
    fi
fi
if [[ $kind == temple ]]; then
    python3 n64/tools/check_campaign.py build/n64/ref/temple-full-2/campaign.csv "$out/rom.csv" \
        --reference-entities build/n64/ref/temple-full-2/entities.csv \
        --actual-entities "$out/rom-entities.csv" > "$out/rom-order.json"
    python3 n64/tools/check_regeneration.py build/n64/ref/temple-full-2/campaign.csv "$out/rom.csv" \
        --reference-entities build/n64/ref/temple-full-2/entities.csv \
        --actual-entities "$out/rom-entities.csv" > "$out/regeneration.json"
    python3 n64/tools/check_music_order.py build/n64/assets/t1 "$out/rom.csv" "$out/ares/log.txt" > "$out/music-order.json"
    python3 n64/tools/check_effect_order.py build/n64/assets/t1 "$out/host.log" "$out/ares/log.txt" > "$out/effect-order.json"
fi
python3 n64/tools/check_audio_counters.py "$out/ares/log.txt" > "$out/audio-counters.json"
echo "ok      $kind gameplay factory proof: $out"
