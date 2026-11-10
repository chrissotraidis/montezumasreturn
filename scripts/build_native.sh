#!/usr/bin/env bash
# Import one pinned disc, regenerate its AOT code, and build ARM64 macOS hosts.
set -euo pipefail

root=$(cd "$(dirname "$0")/.." && pwd -P)
cd "$root"
[[ $(uname -m) == arm64 && $(uname -s) == Darwin ]] || { echo "Apple Silicon macOS required" >&2; exit 1; }
rebuild=
prepare_only=
mobile_prepare=
for option in "$@"; do
    case "$option" in
        --regenerate) rebuild=$option ;;
        --prepare-only) prepare_only=1 ;;
        --mobile-prepare) prepare_only=1; mobile_prepare=1 ;;
        *) echo "Usage: $0 [--regenerate] [--prepare-only | --mobile-prepare]" >&2; exit 2 ;;
    esac
done
kit="$root/local/tools/recomp-toolkit"
kit_output="$root/build/native"
play="$root/local/play-us"
py=${MONTE_PYTHON:-python3}
if ! "$py" -c 'import tomllib' 2>/dev/null && command -v python3.13 >/dev/null; then
    py=python3.13
fi
"$py" -c 'import tomllib' 2>/dev/null || { echo "Set MONTE_PYTHON to Python 3.11 or later" >&2; exit 1; }
if command -v brew >/dev/null; then
    bison_prefix=$(brew --prefix bison)
    [[ ! -x "$bison_prefix/bin/bison" ]] || export PATH="$bison_prefix/bin:$PATH"
fi
export SDKROOT
SDKROOT=$(xcrun --sdk macosx --show-sdk-path)
mkdir -p "$kit_output" "$(dirname "$kit")"

kit_url=$("$py" -c 'import json; print(json.load(open("third_party/deps.lock.json"))["recomp-toolkit"]["repository"])')
kit_revision=$("$py" -c 'import json; print(json.load(open("third_party/deps.lock.json"))["recomp-toolkit"]["revision"])')
if [[ ! -d "$kit/.git" ]]; then
    git clone --no-checkout "$kit_url" "$kit"
    git -C "$kit" checkout --detach "$kit_revision"
fi
if [[ $(git -C "$kit" rev-parse HEAD) != "$kit_revision" ]]; then
    echo "$kit must be at $kit_revision" >&2
    exit 1
fi
patches=("$root"/port/*.patch)
if [[ -n "$mobile_prepare" ]]; then
    patches+=("$root"/port/ios/*.patch)
fi
"$py" scripts/apply_toolkit_patches.py "$kit" "${patches[@]}"

"$py" scripts/inventory_inputs.py --extract "$root/local/retail-us" > "$kit_output/disc-manifest.json"
if [[ ! -d "$play" ]]; then
    temporary=$(mktemp -d "$root/local/play-us.XXXXXX")
    trap 'rm -rf "$temporary"' EXIT
    ditto "$root/local/retail-us/DATA" "$temporary"
    mv "$temporary" "$play"
    trap - EXIT
fi

venv="$root/local/tools/recomp-venv"
if [[ ! -x "$venv/bin/python" ]]; then
    "$py" -m venv "$venv"
fi
if ! "$venv/bin/python" -c 'import pefile, PIL, resvg_py' 2>/dev/null; then
    "$venv/bin/python" -m pip install -r "$kit/tools/requirements-library.txt"
fi

if [[ ! -f "$root/local/audit-ghidra/wmonte-map-v3/metadata.txt" ]]; then
    scripts/analyze_wmonte.sh
fi
"$venv/bin/python" "$kit/tools/setup.py" --game-dir "$root/port" --build-root "$kit_output" \
    --install "$root/local/retail-us/DATA"

if [[ ! -f "$kit_output/recomp/gen/table.c" || ! -s "$kit_output/recomp/gen/symbols.json" ||
      "$rebuild" == "--regenerate" ]]; then
    cargo build --manifest-path "$kit/translator/Cargo.toml" --locked --release -p recomp-translate
    "$venv/bin/python" - "$root" "$kit_output" <<'PY'
from pathlib import Path
import sys
root, output = map(Path, sys.argv[1:])
sys.path.insert(0, str(root / "local/tools/recomp-toolkit/tools"))
import build, game_config
cfg = game_config.load(root / "port", output)
build.write_translation_input(cfg, output)
PY
    stage=$(mktemp -d "$kit_output/recomp/gen.XXXXXX")
    trap 'rm -rf "$stage"' EXIT
    "$kit/translator/target/release/recomp-translate" \
        --input "$kit_output/recomp/translate-input.json" --out "$stage" \
        --report "$kit_output/recomp/translate-report.json"
    [[ -s "$stage/symbols.json" ]]
    rm -rf "$kit_output/recomp/gen"
    mv "$stage" "$kit_output/recomp/gen"
    trap - EXIT
fi

# The toolkit's runtime and bundle builders look beside gen/, not inside it.
symbols="$kit_output/recomp/symbols.json"
if ! cmp -s "$kit_output/recomp/gen/symbols.json" "$symbols"; then
    staged_symbols=$(mktemp "$kit_output/recomp/symbols.XXXXXX")
    trap 'rm -f "$staged_symbols"' EXIT
    install -m 0644 "$kit_output/recomp/gen/symbols.json" "$staged_symbols"
    mv "$staged_symbols" "$symbols"
    trap - EXIT
fi

[[ -z "$prepare_only" ]] || exit 0
cmake -S "$kit" -B "$kit_output/host" -G Ninja -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_OSX_ARCHITECTURES=arm64 -DCMAKE_OSX_SYSROOT="$SDKROOT" \
    -DPython3_EXECUTABLE="$venv/bin/python" -DRECOMP_GAME_DIR="$root/port" \
    -DRECOMP_BUILD_ROOT="$kit_output" -DRECOMP_TRANSLATE=ON -DRECOMP_PCODE_LIB= \
    -DRECOMP_PCODE_BRIDGE= -DRECOMP_VIDEO="${MONTE_VIDEO:-ON}"
cmake --build "$kit_output/host" --parallel "${MONTE_JOBS:-8}" --target recomp_headless recomp_app
file "$kit_output/MontezumaReturn.app/Contents/MacOS/MontezumaReturn"
