#!/bin/sh
set -eu
root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
out="$root/build/ScenePreview"
mkdir -p "$root/build"
xcrun swiftc -O -target arm64-apple-macos13.0 "$root/src/render/ScenePreview.swift" -o "$out"
printf '%s\n' "$out"
