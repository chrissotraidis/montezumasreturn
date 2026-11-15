#!/usr/bin/env bash
# PadMint's backend: build a personal iPhone and iPad app, or Mac app, from the
# player's disc.
set -euo pipefail

root=$(cd "$(dirname "$0")/.." && pwd -P)
disc= output= jobs=8 target=ios
usage="Usage: $0 --disc ISO --output FILE [--target ios|macos] [--jobs N]"
while [[ $# -gt 0 ]]; do
    case "$1" in
        --disc) disc=$2; shift 2 ;;
        --output) output=$2; shift 2 ;;
        --target) target=$2; shift 2 ;;
        --jobs) jobs=$2; shift 2 ;;
        *) echo "$usage" >&2; exit 2 ;;
    esac
done
[[ -f "$disc" && -n "$output" && ( "$target" == ios || "$target" == macos ) ]] || { echo "$usage" >&2; exit 2; }

expected=9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af
actual=$(shasum -a 256 "$disc" | cut -d ' ' -f 1)
[[ "$actual" == "$expected" ]] || {
    echo "This is not the supported U.S. V1.29W disc image (SHA-256 $actual)." >&2
    exit 1
}

# The build scripts read the disc from ref/, which Git ignores.
pinned="$root/ref/Montezuma's Return! (USA).iso"
mkdir -p "$root/ref"
if [[ ! -e "$pinned" ]]; then
    ln -s "$(cd "$(dirname "$disc")" && pwd -P)/$(basename "$disc")" "$pinned"
fi
staging=$(mktemp -d)
trap 'rm -rf "$staging"' EXIT
mkdir -p "$(dirname "$output")"

if [[ "$target" == macos ]]; then
    MONTE_JOBS=$jobs "$root/scripts/build_native.sh"
    app="$root/build/native/MontezumaReturn.app"
    [[ -x "$app/Contents/MacOS/MontezumaReturn" ]] || { echo "The app was not built: $app" >&2; exit 1; }
    ditto -c -k --sequesterRsrc --keepParent "$app" "$staging/app.zip"
    mv "$staging/app.zip" "$output"
    echo "Built $output"
    exit 0
fi

rustup target add aarch64-apple-ios >/dev/null
MONTE_JOBS=$jobs "$root/scripts/build_ios.sh" --unsigned-device
app="$root/build/mobile/unsigned-device/ios/MontezumaReturn.app"
[[ -x "$app/MontezumaReturn" ]] || { echo "The app was not built: $app" >&2; exit 1; }
mkdir "$staging/Payload"
ditto "$app" "$staging/Payload/MontezumaReturn.app"
(cd "$staging" && ditto -c -k --sequesterRsrc --keepParent Payload app.ipa)
mv "$staging/app.ipa" "$output"
echo "Built $output"
