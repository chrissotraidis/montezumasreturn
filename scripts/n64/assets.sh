#!/usr/bin/env bash
# Convert a level from the player's disc and stage it for the ROM filesystem.
# Usage: scripts/n64/assets.sh [t1] [T1.LEV]
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
level="${1:-t1}"
archive="$mr64_repo/local/retail-us/DATA/$level.wpr"
# The retail disc uses an uppercase B for Bonus5.
if [[ "$level" == bonus5 && ! -f "$archive" ]]; then archive="$mr64_repo/local/retail-us/DATA/Bonus5.wpr"; fi
conv="${MR64_ASSET_OUT:-$mr64_repo/build/n64/assets/$level}"
fs="${MR64_FS_ROOT:-$mr64_repo/build/n64/fs}/$level"
[[ -f $archive ]] || { echo "Missing $archive; see docs/INPUTS.md" >&2; exit 1; }
record="${2:-$level.LEV}"
conversion_args=(--level "$record" --replace)
case "${MR64_TEMPLE_AUTHORED_CONTACTS:-0}" in
    0) ;;
    1) if [[ "$level" == t1 && "$record" == [Tt]1.[Ll][Ee][Vv] ]]; then conversion_args+=(--authored-planes); fi ;;
    *) echo "MR64_TEMPLE_AUTHORED_CONTACTS must be 0 or 1" >&2; exit 2 ;;
esac
[[ ${MR64_DRAGONFLY_DRAIN_PROBE:-0} != 1 ]] || conversion_args+=(--dragonfly-drain-probe)
case "${MR64_SCENE_LIGHTING:-0}" in
    0) ;;
    1) conversion_args+=(--scene-lighting) ;;
    *) echo "MR64_SCENE_LIGHTING must be 0 or 1" >&2; exit 1 ;;
esac
case "${MR64_ROOM_LIGHTING:-none}" in
    none) ;;
    flat) conversion_args+=(--room-lighting flat) ;;
    *) echo "MR64_ROOM_LIGHTING must be none or flat" >&2; exit 1 ;;
esac
python3 "$mr64_repo/n64/tools/mr64conv.py" "${conversion_args[@]}" "$archive" "$conv"
mkdir -p "$fs/tex" "$fs/music" "$fs/effects"
find "$fs" -type f -delete
cp "$conv/level.bin" "$fs/level.bin"
cp "$conv/objects.bin" "$fs/objects.bin"
cp "$conv/events.bin" "$fs/events.bin"
cp "$conv/actors.bin" "$fs/actors.bin"
cp "$conv/combat.bin" "$fs/combat.bin"
cp "$conv/factories.bin" "$fs/factories.bin"
cp "$conv/particles.bin" "$fs/particles.bin"
cp "$conv/animations.bin" "$fs/animations.bin"
cp "$conv/animprog.bin" "$fs/animprog.bin"
cp "$conv/gameplay.bin" "$fs/gameplay.bin"
if [[ -f "$conv/swimming.bin" ]]; then cp "$conv/swimming.bin" "$fs/swimming.bin"; fi
for optional in clip-actions throw-actions bumpers inventory forces scene-lights light-messages particle-lights room-materials room-lighting; do
    if [[ -f "$conv/$optional.bin" ]]; then cp "$conv/$optional.bin" "$fs/$optional.bin"; fi
done
cp "$conv/music.bin" "$fs/music.bin"
shopt -s nullglob
for stream in "$conv"/music/*.wav64; do cp "$stream" "$fs/music/"; done
cp "$conv/effects.bin" "$fs/effects.bin"
cp "$conv/saveid.bin" "$fs/saveid.bin"
for stream in "$conv"/effects/*.wav64; do cp "$stream" "$fs/effects/"; done
shopt -u nullglob
cp "$conv/portals.bin" "$fs/portals.bin"
case "${MR64_INCLUDE_TEST_RECORDINGS:-1}" in
    0) ;;
    1)
recording="$mr64_repo/local/retail-us/DATA/$level.rec"
[[ -f $recording ]] && python3 "$mr64_repo/n64/tools/mr64rec.py" "$recording" "$fs/${level}rec.bin" >/dev/null
# Optional autopilot path from a native reference run (scripts/verify_native_replays.py).
reference="$mr64_repo/build/n64/ref/$level-replay-1/$level/trace.csv"
if [[ -f $reference ]]; then
    python3 "$mr64_repo/n64/tools/mr64route.py" "$reference" "$fs/${level}route.bin" >/dev/null
    # The later route starts in ENTER, after the rocking slab in NGCAVE.
    python3 "$mr64_repo/n64/tools/mr64route.py" --from-tick 930 "$reference" "$fs/${level}routeB.bin" >/dev/null
    # And in CURVE, after the flexing platform in FLEX.
    python3 "$mr64_repo/n64/tools/mr64route.py" --from-tick 2669 "$reference" "$fs/${level}routeC.bin" >/dev/null
    # N3 routes: the opening fall, a jump sequence and walking with turns, plus two more.
    python3 "$mr64_repo/n64/tools/segments.py" --reference "$reference" --replay "$fs/${level}rec.bin" \
        --length 80 --starts 3 443 253 2443 1893 --write-bin "$fs/${level}segs.bin" >/dev/null
fi
        ;;
    *) echo "MR64_INCLUDE_TEST_RECORDINGS must be 0 or 1" >&2; exit 1 ;;
esac
for png in "$conv"/tex/*.png; do
    "$N64_INST/bin/mksprite" --format CI4 --output "$fs/tex" "$png" >/dev/null
done
stage_player=${MR64_STANDALONE_PLAYER_ASSETS:-0}
if [[ "$level" == t1 && "${2:-T1.LEV}" == T1.LEV ]]; then stage_player=1; fi
if [[ ${MR64_PLAYER_OPENING:-0} == 1 && $stage_player == 1 ]]; then
    python3 "$mr64_repo/n64/tools/player_opening_assets.py" "$mr64_repo/local/retail-us/DATA" "$conv/player"
    mkdir -p "$fs/player"
    cp "$conv"/player/*.bin "$fs/player/"
    "$N64_INST/bin/mksprite" --format CI4 --output "$fs/player" "$conv"/player/tex/*.png >/dev/null
fi
frontend_default=0
[[ "$level" != t1 ]] || frontend_default=1
if [[ ${MR64_FRONTEND_ASSETS:-$frontend_default} == 1 ]]; then
    python3 "$mr64_repo/n64/tools/menu_assets.py" "$mr64_repo/local/retail-us" "$conv/menu"
    mkdir -p "$fs/menu" "$conv/menu/body" "$conv/menu/heading" "$conv/menu/small"
    "$N64_INST/bin/mksprite" --format RGBA16 --output "$fs/menu" "$conv/menu/title.png" "$conv/menu/stone.png" "$conv/menu/temple.png" "$conv/menu/hat.png" "$conv/menu/health.png" "$conv/menu/inventory.png" >/dev/null
    fonts="$mr64_repo/ref/libdragon/examples/fontgallery/assets"
    "$N64_INST/bin/mkfont" --size 14 --outline 1 --output "$conv/menu/body" "$fonts/Lato.ttf" >/dev/null
    "$N64_INST/bin/mkfont" --size 22 --outline 1 --output "$conv/menu/heading" "$fonts/abaddon.ttf" >/dev/null
    "$N64_INST/bin/mkfont" --size 11 --outline 1 --output "$conv/menu/small" "$fonts/Lato.ttf" >/dev/null
    cp "$conv/menu/body/Lato.font64" "$fs/menu/body.font64"
    cp "$conv/menu/heading/abaddon.font64" "$fs/menu/heading.font64"
    cp "$conv/menu/small/Lato.font64" "$fs/menu/small.font64"
fi
du -sh "$fs"
