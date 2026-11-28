#!/usr/bin/env bash
# Build a host-controlled Temple replay, then prove the same inputs in ares.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
cd "$mr64_repo"
label="${1:-temple-$(date +%Y%m%d-%H%M%S)}"
rom="${2:-n4_temple}"
[[ $rom == n4_temple || $rom == n4_restart || $rom == n4_profile || $rom == n4_av || $rom == n4_temple_hud || $rom == n4_av_pipeline || $rom == n4_factory_sounds || $rom == n4_depth_temple ]] || { echo "Unknown Temple probe: $rom" >&2; exit 1; }
if [[ $rom == n4_depth_temple ]]; then export MR64_DEPTH_TRACE=1; fi
out="$mr64_repo/build/n64/campaign/$label"
[[ ! -e $out ]] || { echo "Choose a fresh run label: $out" >&2; exit 1; }
mkdir -p "$out"
git rev-parse HEAD > "$out/commit.txt"
git diff --stat > "$out/worktree.txt"
bash scripts/n64/doctor.sh
if [[ $rom == n4_temple_hud ]]; then export MR64_SCENE_LIGHTING=1 MR64_ROOM_LIGHTING=flat MR64_FRONTEND_ASSETS=1; fi
bash scripts/n64/assets.sh t1 > "$out/assets.log"
python3 n64/tools/check_animation.py build/n64/assets/t1 > "$out/animation.json"
bash scripts/n64/sim.sh "$out/sim.log"
opening_options=()
if [[ $rom != n4_temple_hud ]]; then
    opening="$(mr64_campaign_opening)"
    shasum -a 256 "$opening" > "$out/opening-hash.txt"
    opening_options+=(--inputs-from "$opening" --inputs-through 10000)
fi
MR64_ENTITY_NAMES=SOUTHBRIDGE,NORTHBRIDGE MR64_EVENT_TRACE=1 \
    python3 n64/tools/sim_feedback.py fixtures.temple_n64 "$out/temple.bin" \
    --trace "$out/host.csv" --entities "$out/host-entities.csv" \
    --dt-from build/n64/ref/temple-complete-1/campaign.csv \
    "${opening_options[@]}" > "$out/host.log" 2>&1
reference=build/n64/ref/temple-full-2
python3 n64/tools/check_campaign.py "$reference/campaign.csv" "$out/host.csv" \
    --reference-entities "$reference/entities.csv" --actual-entities "$out/host-entities.csv" \
    > "$out/host-order.json"
cp "$out/temple.bin" build/n64/fs/t1/temple.bin
build_targets=(campaign)
ares_options=(--timeout 900)
if [[ $rom == n4_factory_sounds ]]; then build_targets+=(factorysounds); fi
if [[ $rom == n4_depth_temple ]]; then build_targets+=(depthcampaign); fi
if [[ $rom == n4_profile || $rom == n4_av || $rom == n4_temple_hud || $rom == n4_av_pipeline ]]; then
    if [[ $rom == n4_temple_hud ]]; then build_targets+=(templehud);
    elif [[ $rom == n4_av_pipeline ]]; then build_targets+=(avpipeline);
    elif [[ $rom == n4_av ]]; then build_targets+=(av); else build_targets+=(profile); fi
    ares_options+=(--video-sync --audio "${MR64_AUDIO_DRIVER:-SDL}")
fi
bash scripts/n64/build.sh "${build_targets[@]}" > "$out/build.log" 2>&1
shasum -a 256 "$out/temple.bin" build/n64/fs/t1/*.bin build/n64/fs/t1/music/*.wav64 \
    build/n64/fs/t1/effects/*.wav64 "build/n64/rom/$rom.z64" > "$out/hashes.txt"
python3 scripts/n64/run_ares.py "build/n64/rom/$rom.z64" "$out/ares" \
    "${ares_options[@]}" > "$out/ares.json"
python3 n64/tools/campaign_log.py "$out/ares/log.txt" "$out/rom.csv" "$out/rom-entities.csv"
python3 n64/tools/compare_replay.py "$out/host.csv" "$out/rom.csv" > "$out/parity.json"
python3 n64/tools/check_regeneration.py "$reference/campaign.csv" "$out/rom.csv" \
    --reference-entities "$reference/entities.csv" --actual-entities "$out/rom-entities.csv" \
    > "$out/regeneration.json"
python3 n64/tools/check_campaign.py "$reference/campaign.csv" "$out/rom.csv" \
    --reference-entities "$reference/entities.csv" --actual-entities "$out/rom-entities.csv" \
    > "$out/rom-order.json"
python3 n64/tools/check_music_order.py build/n64/assets/t1 "$out/rom.csv" "$out/ares/log.txt" \
    > "$out/music-order.json"
python3 n64/tools/check_residency.py build/n64/assets/t1 "$out/ares/log.txt" > "$out/residency.json"
python3 n64/tools/check_audio_counters.py "$out/ares/log.txt" > "$out/audio-counters.json"
python3 n64/tools/check_effect_order.py build/n64/assets/t1 "$out/host.log" "$out/ares/log.txt" \
    > "$out/effect-order.json"
if [[ $rom == n4_depth_temple ]]; then
    python3 n64/tools/check_body_depth_replay.py "$out/host.log" "$out/ares/log.txt" > "$out/body-depth.json"
    python3 n64/tools/check_strike_replay.py "$out/host.log" "$out/ares/log.txt" "$out/temple.bin" --require-air > "$out/strikes.json"
fi
if [[ $rom == n4_factory_sounds ]]; then
    python3 n64/tools/check_sound_factories.py build/n64/assets/t1 "$out/temple.bin" "$out/ares/log.txt" > "$out/sound-factories.json"
fi
if [[ $rom == n4_profile || $rom == n4_av || $rom == n4_temple_hud || $rom == n4_av_pipeline ]]; then
    python3 n64/tools/check_profile.py "$out/ares/log.txt" > "$out/profile.json"
fi
if [[ $rom == n4_av || $rom == n4_temple_hud || $rom == n4_av_pipeline ]]; then
    capture_options=()
    if [[ $rom == n4_temple_hud ]]; then capture_options+=(--temple-hud); fi
    python3 n64/tools/av_log.py "$out/ares/log.txt" "$out/captures" "${capture_options[@]}" > "$out/captures.json"
fi
echo "ok      Temple controller replay, host/ROM parity and native event order: $out"
