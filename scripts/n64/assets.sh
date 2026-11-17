#!/usr/bin/env bash
# Convert a level from the player's disc and stage it for the ROM filesystem.
# Usage: scripts/n64/assets.sh [t1]
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
level="${1:-t1}"
archive="$mr64_repo/local/retail-us/DATA/$level.wpr"
conv="$mr64_repo/build/n64/assets/$level"
fs="$mr64_repo/build/n64/fs/$level"
[[ -f $archive ]] || { echo "Missing $archive; see docs/INPUTS.md" >&2; exit 1; }
python3 "$mr64_repo/n64/tools/mr64conv.py" --replace "$archive" "$conv"
mkdir -p "$fs/tex"
find "$fs" -type f -delete
cp "$conv/level.bin" "$fs/level.bin"
for png in "$conv"/tex/*.png; do
    "$N64_INST/bin/mksprite" --format CI4 --output "$fs/tex" "$png" >/dev/null
done
du -sh "$fs"
