#!/usr/bin/env bash
# Build an interactive Temple demo from the player's extracted retail data.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
cd "$mr64_repo"
export PATH="$mr64_repo/local/n64/venv/bin:$PATH"
if command -v xcrun >/dev/null 2>&1; then export SDKROOT="$(xcrun --sdk macosx --show-sdk-path)"; fi
label="${1:-temple-demo-$(date -u +%Y%m%d-%H%M%S)}"
[[ "$label" =~ ^[A-Za-z0-9._-]+$ ]] || { echo "Use a simple fresh build label" >&2; exit 2; }
case "${2:-standard}" in
    standard) export MR64_RDP_COMPAT=0 ;;
    rdp-compat) export MR64_RDP_COMPAT=1 ;;
    *) echo "Choose standard or rdp-compat for the render queue." >&2; exit 2 ;;
esac
out="$mr64_repo/build/n64/demo/$label"
[[ ! -e "$out" ]] || { echo "Existing demo preserved; choose a fresh label: $out" >&2; exit 2; }
mkdir -p "$(dirname "$out")"
mkdir "$out"
python3 scripts/n64/demo_provenance.py "$mr64_repo" "$out"
bash scripts/n64/doctor.sh --build-only > "$out/doctor.log"
MR64_ASSET_OUT="$out/assets" MR64_FS_ROOT="$out/fs" MR64_INCLUDE_TEST_RECORDINGS=0 MR64_FRONTEND_ASSETS=1 \
MR64_SCENE_LIGHTING=1 MR64_ROOM_LIGHTING=flat \
    bash scripts/n64/assets.sh t1 T1.LEV > "$out/assets.log" 2>&1
# The SDK writes its final ROM into make's working directory.
make -C "$out" -f "$mr64_repo/n64/engine/Makefile" VPATH="$mr64_repo/n64/engine" \
    -j8 BUILD_DIR="$out/obj" FS_ROOT="$out/fs" n4_play.z64 > "$out/build.log" 2>&1
mv "$out/n4_play.z64" "$out/Temple-Demo.z64"
python3 n64/tools/check_campaign_files.py "$out/fs/t1" "$out/obj/t1.dfs" "$out/Temple-Demo.z64" > "$out/cartridge-files.json"
python3 scripts/n64/rom_order.py "$out/Temple-Demo.z64" "$out/Temple-Demo.n64"
python3 n64/tools/playtest_profile.py "$out" > "$out/profile.log"
if [[ "$MR64_RDP_COMPAT" == 1 ]]; then
    bash scripts/n64/launch_parallel_demo.sh --print-core-options > "$out/Temple-Demo.opt"
    cp -p scripts/n64/launch_parallel_demo.sh "$out/Launch Temple in RetroArch.command"
fi
python3 - "$out" <<'PYCODE'
from pathlib import Path
import hashlib,json,os,sys
out=Path(sys.argv[1])
rom=out/'Temple-Demo.z64'
manifest=dict(scope='Interactive Temple N64 demo; visual QA status in Verification.md',
              render_mode='rdp-compat' if os.environ['MR64_RDP_COMPAT']=='1' else 'standard',
              rom=rom.name,bytes=rom.stat().st_size,sha256=hashlib.sha256(rom.read_bytes()).hexdigest(),
              n64_sha256=hashlib.sha256((out/'Temple-Demo.n64').read_bytes()).hexdigest(),
              base_commit=(out/'base-commit.txt').read_text().strip(),
              source_sha256=json.loads((out/'source-sha256.json').read_text()),
              asset_sha256={p.relative_to(out/'fs/t1').as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((out/'fs/t1').rglob('*')) if p.is_file()})
(out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
launcher='#!/bin/bash\nset -euo pipefail\ndemo_dir="$(cd -- "$(dirname -- "$0")" && pwd -P)"\nares_bin="${MR64_ARES:-/Applications/ares.app/Contents/MacOS/ares}"\n[[ -x "$ares_bin" ]] || { echo "Set MR64_ARES to your ares executable, or open Temple-Demo.z64 in a compatible emulator."; exit 1; }\ncd "$demo_dir"\nexec /usr/bin/script -aq "$demo_dir/session.log" "$ares_bin" --system "Nintendo 64" --settings-file "$demo_dir/settings.bml" --no-file-prompt "$demo_dir/Temple-Demo.z64"\n'
p=out/'Launch Temple.command';p.write_text(launcher);p.chmod(0o755)
(out/'Play Guide.txt').write_text("TEMPLE — N64 DEMO\n\nOpen Launch Temple.command on macOS, or load Temple-Demo.z64 in a compatible\nN64 emulator with 8 MiB RAM. The supplied keyboard profile is for macOS ares.\n\nTITLE AND MENUS\nEnter: open the title menu / confirm / pause or resume\nArrow up/down: select an item\nSpace: confirm   X: back\nPlay Temple begins the level. Load Game restores a Controller Pak save.\nControls shows controller mappings; Q/E switches to the keyboard help page.\nRestart, return to title and loading during play use a safe confirmation.\n\nIN THE LEVEL\nArrows: move forward/back and turn\nA / D: strafe   W / S: look up/down; release restores automatic view\nSpace: jump / release rope   Z: punch   X: kick   Enter: pause/resume\nThe pause menu has Resume, Save Game, Load Game, Controls, Restart and Title.\nQ in Pause: save shortcut   E in Pause: open the load confirmation\nUse arrows and Space on completion/game over to play again or return to title.\n\nThe opening drops through CANNY/FUNNEL into NGCAVE over roughly nine seconds.\nQuit the emulator normally to flush saves. Keep this folder's saves directory.\nEarlier demo/playtest folders are preserved. See Verification.md for actual\nchecks and remaining limitations. This is the Temple demo, not the full N64 game.\nThe original macOS port is a separate source build path in the same repository.\n")
(out/'Verification.md').write_text('# Demo verification\n\nBuild complete. Fresh-launch, interactive controls and direct visual QA are pending.\n')
print(out/'Launch Temple.command')
print('ROM SHA-256: '+manifest['sha256'])
PYCODE
