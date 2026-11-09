#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
uname -m
sw_vers
xcode-select -p
xcodebuild -version
xcodebuild -showsdks
for tool in cmake ninja cargo 7zz git; do
    command -v "$tool" || { echo "Missing: $tool"; exit 1; }
done
if command -v brew >/dev/null; then
    bison_prefix="$(brew --prefix bison)"
    [[ ! -x "$bison_prefix/bin/bison" ]] || export PATH="$bison_prefix/bin:$PATH"
fi
bison --version | sed -n '1p'
cmake --version | sed -n '1p'
cargo --version
python3 scripts/inventory_inputs.py
