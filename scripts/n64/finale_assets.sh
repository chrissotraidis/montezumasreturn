#!/usr/bin/env bash
# Encode the full retail finale once in the private campaign filesystem.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
out="${1:?fresh ending directory}"
mkdir "$out"
videoconv64 --codec h264 --width 320 --fps 15 --quality 85 --profile none --quick \
    --ffmpeg-opts "-threads 1" --audio-parms 22050,2 --no-progress -o "$out" \
    "$mr64_repo/local/retail-us/VIDEO/FINAL.SMK"
test -s "$out/FINAL.h264" && test -s "$out/FINAL.wav64"
