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
manifest=$(mktemp "$kit_output/disc-manifest.XXXXXX")
trap 'rm -f "$manifest"' EXIT
"$py" scripts/inventory_inputs.py --extract "$root/local/retail-us" > "$manifest"
mv "$manifest" "$kit_output/disc-manifest.json"
trap - EXIT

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
patches+=("$root"/port/overlays/apple-input.patch
          "$root"/port/overlays/controller-menu.patch "$root"/port/overlays/input-finalize.patch)
if [[ -n "$mobile_prepare" ]]; then
    patches+=("$root"/port/overlays/galaxypad-layout.patch "$root"/port/overlays/mobile-framing.patch)
fi
patches+=("$root"/port/overlays/apple-game-view.patch "$root"/port/overlays/apple-menu-detail.patch "$root"/port/overlays/controller-feel.patch
          "$root"/port/overlays/sharp-pixels.patch)
if [[ -n "$mobile_prepare" ]]; then
    patches+=("$root"/port/overlays/mobile-polish.patch "$root"/port/overlays/harkinian-pad.patch
              "$root"/port/overlays/ipad-controls.patch)
else
    # The iOS campaign test keeps its own pinned audio clock (port/ios/campaign-test.patch).
    patches+=("$root"/port/overlays/headless-pinned-audio.patch "$root"/port/overlays/mac-deployment.patch
              "$root"/port/overlays/mac-keyboard.patch "$root"/port/overlays/mac-game-view.patch)
fi
"$py" scripts/apply_toolkit_patches.py "$kit" "${patches[@]}"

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

"$venv/bin/python" - "$root" "$kit_output" "$rebuild" <<'PY'
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

root, output = map(Path, sys.argv[1:3])
sys.path.insert(0, str(root / "local/tools/recomp-toolkit/tools"))
import build, game_config

cfg = game_config.load(root / "port", output)
input_path = build.write_translation_input(cfg, output)
fingerprint = build.rust_translation_fingerprints(cfg, output)["main"] + "\n"
recomp = output / "recomp"
gen = recomp / "gen"
stamp = recomp / "translation-input.sha256"
if (not sys.argv[3] and stamp.is_file() and stamp.read_text() == fingerprint
        and all(path.is_file() and path.stat().st_size for path in
                (gen / "table.c", gen / "symbols.json"))):
    print("Reusing generated retail code (translation inputs match)")
    sys.exit(0)

reason = "requested" if sys.argv[3] else "translation inputs changed or output is missing"
print(f"Regenerating retail code ({reason})", flush=True)
with tempfile.TemporaryDirectory(prefix="translation.", dir=recomp) as tmp:
    stage = Path(tmp) / "gen"
    stage.mkdir()
    report = Path(tmp) / "translate-report.json"
    subprocess.run([str(build.rust_translator(output)), "--input", str(input_path),
                    "--out", str(stage), "--report", str(report)], check=True)
    if not all(path.is_file() and path.stat().st_size for path in
               (stage / "table.c", stage / "symbols.json", report)):
        raise RuntimeError("Translator did not produce the required output")
    stamp.unlink(missing_ok=True)
    if gen.exists():
        shutil.rmtree(gen)
    stage.rename(gen)
    report.replace(recomp / report.name)
    staged_stamp = Path(tmp) / stamp.name
    staged_stamp.write_text(fingerprint)
    staged_stamp.replace(stamp)
PY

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
# Match the minimum OS declared by the packaged app, including compiler subprocesses.
export MACOSX_DEPLOYMENT_TARGET=13.0
cmake -S "$kit" -B "$kit_output/host" -G Ninja -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_OSX_ARCHITECTURES=arm64 -DCMAKE_OSX_DEPLOYMENT_TARGET="$MACOSX_DEPLOYMENT_TARGET" -DCMAKE_OSX_SYSROOT="$SDKROOT" \
    -DPython3_EXECUTABLE="$venv/bin/python" -DRECOMP_GAME_DIR="$root/port" \
    -DRECOMP_BUILD_ROOT="$kit_output" -DRECOMP_TRANSLATE=ON -DRECOMP_PCODE_LIB= \
    -DRECOMP_PCODE_BRIDGE= -DRECOMP_VIDEO="${MONTE_VIDEO:-ON}"
cmake --build "$kit_output/host" --parallel "${MONTE_JOBS:-8}" --target recomp_headless recomp_app
file "$kit_output/MontezumaReturn.app/Contents/MacOS/MontezumaReturn"
"$py" scripts/verify_macos_bundle.py "$kit_output/MontezumaReturn.app"
