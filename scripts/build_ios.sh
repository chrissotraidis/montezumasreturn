#!/usr/bin/env bash
# Compile the same private AOT translation for iPhone and iPad.
set -euo pipefail

root=$(cd "$(dirname "$0")/.." && pwd -P)
cd "$root"
mode=simulator
regenerate=()
campaign_test=OFF
for option in "$@"; do
    case "$option" in
        --simulator) mode=simulator ;;
        --unsigned-device) mode=unsigned-device ;;
        --device) mode=device ;;
        --campaign-test) campaign_test=ON ;;
        --regenerate) regenerate+=("$option") ;;
        *) echo "Usage: $0 [--simulator | --unsigned-device | --device] [--regenerate] [--campaign-test]" >&2; exit 2 ;;
    esac
done
[[ "$campaign_test" == OFF || "$mode" == simulator ]] || { echo "Campaign test builds require Simulator." >&2; exit 2; }

sdk=iphoneos
rust_target=aarch64-apple-ios
generator=Ninja
unsigned=OFF
team=${RECOMP_IOS_TEAM:-}
case "$mode" in
    simulator) sdk=iphonesimulator; rust_target=aarch64-apple-ios-sim ;;
    unsigned-device) unsigned=ON ;;
    device)
        generator=Xcode
        [[ -n "$team" ]] || { echo "Set RECOMP_IOS_TEAM to your development team for a signed device build." >&2; exit 2; }
        ;;
esac
xcrun --sdk "$sdk" --show-sdk-path >/dev/null
rustup target list --installed | awk -v target="$rust_target" '$0 == target { found=1 } END { exit !found }' || {
    echo "Install the Rust target with: rustup target add $rust_target" >&2; exit 1;
}

"$root/scripts/build_native.sh" --mobile-prepare ${regenerate[@]+"${regenerate[@]}"}
kit="$root/local/tools/recomp-toolkit"

output="$root/build/mobile/$mode"
mkdir -p "$output/recomp"
"$root/local/tools/recomp-venv/bin/python" "$root/scripts/generate_ios_disc_manifest.py" \
    "$root/build/native/disc-manifest.json" "$output/recomp/monte_disc_manifest.inc"
link_input() {
    if [[ -L "$2" && $(readlink "$2") == "$1" ]]; then
        return
    fi
    [[ ! -e "$2" && ! -L "$2" ]] || { echo "Unexpected existing build input: $2" >&2; exit 1; }
    ln -s "$1" "$2"
}
link_input "$root/build/native/recomp/gen" "$output/recomp/gen"
link_input "$root/local/retail-us/DATA" "$output/original"
if command -v brew >/dev/null; then
    bison_prefix=$(brew --prefix bison)
    [[ ! -x "$bison_prefix/bin/bison" ]] || export PATH="$bison_prefix/bin:$PATH"
fi

cmake -S "$kit" -B "$output/host" -G "$generator" -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_SYSTEM_NAME=iOS -DCMAKE_OSX_SYSROOT="$sdk" -DCMAKE_OSX_ARCHITECTURES=arm64 \
    -DCMAKE_OSX_DEPLOYMENT_TARGET=17.0 -DRECOMP_IOS_TEAM="$team" -DRECOMP_IOS_UNSIGNED="$unsigned" \
    -DRECOMP_IOS_BUNDLE_GAME=OFF -DRECOMP_GAME_DIR="$root/port" -DRECOMP_BUILD_ROOT="$output" \
    -DPython3_EXECUTABLE="$root/local/tools/recomp-venv/bin/python" \
    -DRECOMP_IOS_CAMPAIGN_TEST="$campaign_test" \
    -DRECOMP_TRANSLATE=ON -DRECOMP_PCODE_LIB= -DRECOMP_PCODE_BRIDGE= -DRECOMP_VIDEO="${MONTE_VIDEO:-ON}"
if [[ "$campaign_test" == ON ]]; then
    cmake --build "$output/host" --config Release --parallel "${MONTE_JOBS:-8}" --target recomp_headless
    "$root/local/tools/recomp-venv/bin/python" "$root/scripts/relink_ios_campaign.py" "$output/host"
    "$root/local/tools/recomp-venv/bin/python" "$kit/tools/copy_soundfont.py" --game-dir "$root/port" \
        --dest "$output/ios/recomp/campaign-resources"
    xcrun vtool -show-build "$output/ios/recomp/recomp_ios_campaign"
    exit 0
fi
cmake --build "$output/host" --config Release --parallel "${MONTE_JOBS:-8}" --target recomp_app
app=$(find "$output/ios" -type d -name MontezumaReturn.app -prune -print -quit)
[[ -n "$app" && -x "$app/MontezumaReturn" ]]
if [[ "$mode" == simulator ]]; then
    codesign --force --sign - "$app"
    codesign --verify --strict "$app"
fi
file "$app/MontezumaReturn"
xcrun vtool -show-build "$app/MontezumaReturn"
"$root/local/tools/recomp-venv/bin/python" "$root/scripts/ios_crash_symbols.py" archive "$app"
