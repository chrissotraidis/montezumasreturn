#!/usr/bin/env bash
# Restore the private N64 handoff on a fresh Mac: the disc image into ref/ and
# the native reference traces into build/n64/ref/. Usage:
#   bash scripts/n64/restore_handoff.sh [path/to/montezuma-n64-handoff.zip]
set -euo pipefail
repo="$(cd "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)"
zip="${1:-$repo/ref/montezuma-n64-handoff.zip}"
[[ -f $zip ]] || { echo "Handoff zip not found: $zip" >&2; exit 1; }
work="$repo/build/n64/handoff"
mkdir -p "$work" "$repo/ref" "$repo/build/n64/ref"
unzip -oq "$zip" -d "$work"
src="$work/montezuma-n64-handoff"
(cd "$src" && shasum -a 256 -c SHA256SUMS)
iso="$repo/ref/Montezuma's Return! (USA).iso"
if [[ -f $iso ]]; then
    echo "Disc image already in ref/, left as is."
else
    mv "$src/Montezuma's Return! (USA).iso" "$iso"
    echo "Disc image placed in ref/."
fi
tar -xzf "$src/n64-native-refs.tar.gz" -C "$repo/build/n64/ref"
echo "Native reference traces placed in build/n64/ref/."
echo "Next: follow 'Setting up a fresh Mac' in docs/N64_RESUME.md from step 3."
