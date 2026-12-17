#!/usr/bin/env bash
# Run after build_ios.sh has applied the mobile overlays. Optionally pass
# a private keys.tablet.json from the previous editor as an extra fixture.
set -euo pipefail
root=$(cd "$(dirname "$0")/../../.." && pwd -P)
kit="$root/local/tools/recomp-toolkit"
out="$root/build/mobile/tests"
mkdir -p "$out"
clang++ -std=c++17 -Wall -Wextra -Werror -I"$kit" \
    "$kit"/host/controls/{layout,json,editor,overlay_view,router,vpad}.cpp \
    "$kit"/host/keypad_{layout,modifiers}.cpp "$root/port/ios/tests/tablet_controls_check.cpp" \
    -o "$out/tablet_controls_check"
"$out/tablet_controls_check" "$root/port/layouts/keys.tablet.json" "$@"
