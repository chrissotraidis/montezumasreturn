#!/usr/bin/env bash
# Runs the original Win32 retail game for comparison only.
set -euo pipefail

root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)"
work="$root/local/reference"
cd_mount="$work/cd"
cd_view="$work/wine-cd-tree"
bottle="monte-us-reference"
export CX_BOTTLE_PATH="$work/bottles"
cx="${MR_CROSSOVER_APP:-/Applications/CrossOver.app}/Contents/SharedSupport/CrossOver/bin"
prefix="$CX_BOTTLE_PATH/$bottle"
game="$prefix/drive_c/Montezuma"
fmv="${MR_REFERENCE_FMV:-ON}"
backend="${MR_REFERENCE_DDRAW:-cnc}"
prepare_only="${MR_REFERENCE_PREPARE_ONLY:-0}"
iso="$root/ref/Montezuma's Return! (USA).iso"
iso_hash=9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af
exe_hash=14a6b639f538d15b6920b66f92d981d96d0881b6b29b2831ba5927af6ba8f15b

die() { printf '%s\n' "$*" >&2; exit 1; }
hash_is() {
    local got
    got="$(shasum -a 256 <"$2")"
    [[ "${got%% *}" == "$1" ]] || die "SHA-256 mismatch: $2"
}
if [[ "${1:-}" == "--help" ]]; then
    cat <<'USAGE'
Usage: scripts/reference_crossover.sh [path/to/USA.iso] [-- ORIGINAL_ARGS ...]

Requires CrossOver and the pinned US retail disc. The ISO is mounted read-only.
Optional settings:
  MR_CROSSOVER_APP      Location of CrossOver.app
  MR_REFERENCE_FMV      ON (default) or OFF
  MR_REFERENCE_DDRAW    cnc (default) or builtin
  MR_REFERENCE_TRACE    Wine debug channels, e.g. +seh
  MR_REFERENCE_PREPARE_ONLY  1 to stage and verify without opening the game
USAGE
    exit 0
fi
if [[ $# -gt 0 && "$1" != -- ]]; then
    iso="$1"
    shift
fi
if [[ $# -gt 0 ]]; then
    [[ "$1" == -- ]] || die "Pass original game arguments after --"
    shift
fi
[[ "$fmv" == ON || "$fmv" == OFF ]] || die "MR_REFERENCE_FMV must be ON or OFF"
[[ "$backend" == cnc || "$backend" == builtin ]] || die "MR_REFERENCE_DDRAW must be cnc or builtin"
[[ "$prepare_only" == 0 || "$prepare_only" == 1 ]] || die "MR_REFERENCE_PREPARE_ONLY must be 0 or 1"
[[ -x "$cx/cxbottle" && -x "$cx/wine" ]] || die "CrossOver not found: $cx"
[[ -f "$iso" ]] || die "Retail disc image not found: $iso"
iso="$(cd -- "$(dirname -- "$iso")" && printf '%s/%s\n' "$(pwd -P)" "$(basename -- "$iso")")"
hash_is "$iso_hash" "$iso"
mkdir -p "$cd_mount" "$CX_BOTTLE_PATH" "$work/evidence"

if ! mount | awk -v p="$cd_mount" 'index($0, " on " p " (") { found=1 } END { exit !found }'; then
    hdiutil attach -readonly -nobrowse -mountpoint "$cd_mount" "$iso"
fi
mount | awk -v p="$cd_mount" '
    index($0, " on " p " (") && /read-only/ { found=1 }
    END { exit !found }
' || die "Expected a read-only mount at $cd_mount"

# Verify the mounted image. APFS directory aliases allow Wine to use the
# original disc files with case-insensitive names. The real ISO label is
# supplied as Wine mount metadata because the raw image device is unsupported.
python3 - "$iso" "$cd_mount" "$cd_view" <<'PY'
import os
import plistlib
from pathlib import Path
import subprocess
import sys

iso, source, dest = (Path(arg) for arg in sys.argv[1:])
images = plistlib.loads(subprocess.check_output(["hdiutil", "info", "-plist"]))["images"]
if not any(
    Path(info.get("image-path", "")).resolve() == iso.resolve()
    and any(x.get("mount-point") == str(source) for x in info.get("system-entities", []))
    for info in images
):
    raise SystemExit(f"{source} is not mounted from {iso}")
with iso.open("rb") as f:
    f.seek(16 * 2048)
    pvd = f.read(2048)
if pvd[:7] != b"\x01CD001\x01":
    raise SystemExit("Missing ISO9660 primary volume descriptor")
if dest.is_symlink():
    raise SystemExit(f"Expected a real directory at {dest}")
dest.mkdir(exist_ok=True)
for p in sorted(source.rglob("*")):
    alias = dest / p.relative_to(source)
    if p.is_dir() and not p.is_symlink():
        if alias.is_symlink():
            raise SystemExit(f"Expected a real directory at {alias}")
        alias.mkdir(exist_ok=True)
    elif not alias.is_symlink() and not alias.exists():
        alias.symlink_to(p)
    elif not alias.is_symlink() or Path(os.readlink(alias)) != p:
        raise SystemExit(f"Unexpected file at {alias}")
label = dest / ".windows-label"
if label.is_symlink():
    raise SystemExit(f"Refusing to write through symlink: {label}")
label.write_bytes(pvd[40:72].rstrip(b" ") + b"\n")
PY
hash_is "$exe_hash" "$cd_mount/DATA/wmonte.exe"

if [[ ! -f "$prefix/user.reg" ]]; then
    "$cx/cxbottle" --bottle "$bottle" --create --template win7
fi
wine=("$cx/wine" --bottle "$bottle")
remapped=0
if [[ "$(readlink "$prefix/dosdevices/d:" || true)" != "$cd_view" || -L "$prefix/dosdevices/d::" ]]; then
    # Restart only the dedicated project bottle if its drive mapping changes.
    "${wine[@]}" --ux-app "$cx/wineserver" -k || true
    ln -sfh "$cd_view" "$prefix/dosdevices/d:"
    if [[ -L "$prefix/dosdevices/d::" ]]; then unlink "$prefix/dosdevices/d::"; fi
    remapped=1
fi
"${wine[@]}" reg.exe add 'HKLM\Software\Wine\Drives' /v 'd:' /d cdrom /f
if [[ "$remapped" == 1 ]]; then "${wine[@]}" --ux-app "$cx/wineserver" -k || true; fi
"${wine[@]}" cmd.exe /c 'vol d:' >"$work/volume.log" 2>&1
grep -qi 'Volume in drive d is MONTEZUMA' "$work/volume.log" || die "CD mapping failed: $work/volume.log"

if [[ ! -d "$game" ]]; then
    mkdir "$game"
    cp -p "$cd_mount"/DATA/* "$game/"
fi
hash_is "$exe_hash" "$game/wmonte.exe"
python3 - "$cd_mount/DATA/Monte.cfg" "$game/Monte.cfg" "$fmv" <<'PY'
from pathlib import Path
import sys

source, dest = map(Path, sys.argv[1:3])
if dest.is_symlink():
    raise SystemExit(f"Refusing to write through symlink: {dest}")
dest.write_bytes(source.read_bytes().replace(b"FMV=ON", b"FMV=" + sys.argv[3].encode("ascii")))
PY

if [[ "$backend" == cnc ]]; then
    archive="$work/cnc-ddraw-7.1.0.0.zip"
    archive_hash=0b13ab89a64c9918189b1dadd449ef6ed3cb3b7b19cabd96d8adbd95505bb908
    if [[ ! -f "$archive" ]]; then
        tmp="$(mktemp "$work/cnc-ddraw.XXXXXX")"
        trap 'rm -f -- "$tmp"' EXIT
        curl -fLsS 'https://github.com/FunkyFr3sh/cnc-ddraw/releases/download/v7.1.0.0/cnc-ddraw.zip' -o "$tmp"
        hash_is "$archive_hash" "$tmp"
        mv -- "$tmp" "$archive"
        trap - EXIT
    fi
    hash_is "$archive_hash" "$archive"
    unzip -oq "$archive" ddraw.dll -d "$game"
    cat >"$game/ddraw.ini" <<'INI'
[ddraw]
windowed=true
renderer=gdi
width=960
height=600
maintas=true
INI
    wine+=(--dll ddraw=n,b)
else
    wine+=(--dll ddraw=b)
fi
if [[ -n "${MR_REFERENCE_TRACE:-}" ]]; then wine+=(--debugmsg "$MR_REFERENCE_TRACE"); fi
if [[ "$prepare_only" == 1 ]]; then
    printf 'Prepared and verified the original US WMONTE reference: %s\n' "$game"
    exit 0
fi
printf 'Launching original US WMONTE in CrossOver; log: %s\n' "$work/reference.log"
"${wine[@]}" --workdir 'C:\Montezuma' --cx-app 'C:\Montezuma\wmonte.exe' "$@" 2>&1 | tee "$work/reference.log"
